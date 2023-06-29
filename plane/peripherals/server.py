# Author: Andrew Chen
# See: is.gd/hello109

"""
This script runs on a VPS and simply hanldes data flow between the plane and ground. It does this by
running two processes, one that listens for data from the plane and one that listens for data from the ground.

Whenever it "hears" a new data point, it will pass it along, otherwise it just sends the last data point.
"""

import zmq
import imagezmq
import yaml
import sys

import multiprocessing as mp
from utilities.helpers import CONSTANTS, millis


def Handler(sub_port, pub_port):
    """
    Function that endlessly passes data from one node to another.

    :param str sub_port: The port to listen on for data
    :param str pub_port: The port to publish data to

    Example:
    Reads data from the plane's publisher, and publishes it to the ground's subscriber.
    [Plane: plane_pub] -> [Server: data_sub -> data_pub] -> [Ground: ground_sub]
    """

    context = zmq.Context()

    # Subscribes to the plane's publisher.
    sub = context.socket(zmq.SUB)
    print(f"Listening on port {sub_port}")
    sub.bind(f"tcp://*:{sub_port}")
    sub.setsockopt(zmq.SUBSCRIBE, b"")  # accept any bytes in this subscriber

    # Publishes to the ground's subscriber.
    pub = context.socket(zmq.PUB)
    print(f"Sending on port {pub_port}")
    pub.bind(f"tcp://*:{pub_port}")
    context.setsockopt(zmq.LINGER, 1)

    count = 0
    last_time = millis()
    print("[Server] Waiting for data")
    while True:
        # Try to receive a message from the plane every 10 ms
        if millis() - last_time > 10:
            try:
                data = sub.recv(flags=zmq.NOBLOCK)

                count += 1

                # The count we print here is not accurate as we never unpack the BSON object to grab the id.
                if count < 10 or count % 20 == 0:
                    sys.stdout.write("\r")
                    sys.stdout.write(
                        f"[Server: {sub_port}] - Received data point {count}"
                    )

                if data is not None:
                    if count < 10 or count % 20 == 0:
                        sys.stdout.write(f" - Sending data point {count}\n")
                        sys.stdout.flush()
                    last_data = data
                    pub.send(data)
                    continue

                sys.stdout.flush()

                # If there is no message, send the last message.
                # This can be improved in the future to predict the trajectory
                pub.send(last_data)
                last_time = millis()

            except Exception as e:
                last_time = millis()
                continue


if __name__ == "__main__":
    with open("config.yaml", "r") as yml_file:
        try:
            config = yaml.safe_load(yml_file)
        except yaml.YAMLError as exc:
            print(exc)
    mp.set_start_method("spawn")

    data_server = mp.Process(
        target=Handler, args=(config["plane_pub_port"], config["ground_sub_port"])
    )

    command_server = mp.Process(
        target=Handler, args=(config["ground_pub_port"], config["plane_sub_port"])
    )

    data_server.start()
    command_server.start()
