#!/usr/local/bin/python3.7
# Author: Andrew Chen
# See: is.gd/hello109

"""
This script runs on a VPS and simply hanldes data flow between the plane and ground. It does this by
running two processes, one that listens for data from the plane and one that listens for data from the ground.

Whenever it "hears" a new data point, it will pass it along, otherwise it just sends the last data point.
"""

import zmq
import time
import sys
print (sys.version)

import multiprocessing as mp
from helper import CONSTANTS, millis


def Handler(sub_port, pub_port):
    '''
    Function that endlessly passes data from one node to another.

    :param str sub_port: The port to listen on for data
    :param str pub_port: The port to publish data to

    Example:
    Reads data from the plane's publisher, and publishes it to the ground's subscriber.
    [Plane: plane_pub] -> [Server: data_sub -> data_pub] -> [Ground: ground_sub]
    '''

    data = None
    context = zmq.Context()
    ip = "*"
    # Subscibes to the plane's publisher.
    sub = context.socket(zmq.SUB)
    sub.bind(f"tcp://{ip}:{sub_port}")
    sub.setsockopt(zmq.SUBSCRIBE, b"")  # accept any bytes in this subscriber

    # Publishes to the ground's subscriber.
    pub = context.socket(zmq.PUB)
    pub.bind(f"tcp://{ip}:{pub_port}")
    # context.setsockopt(zmq.LINGER, 1)

    # sub.setsockopt(zmq.SNDHWM, 0)
    sub.setsockopt(zmq.RCVHWM, 0)
    # sub.setsockopt(zmq.CONFLATE, 1)

    pub.setsockopt(zmq.SNDHWM, 0)
    # pub.setsockopt(zmq.RCVHWM, 0)
    # pub.setsockopt(zmq.CONFLATE, 1)

    count = 0
    last_time = millis()
    print("starting handler")

    while True:

        # Try to receive a message from the plane every 10 ms
        try:
            data = sub.recv()
            count += 1

            # The count we print here is not accurate as we never unpack the BSON object to grab the id.
            sys.stdout.write('\r')
            sys.stdout.write(f"[Server: {sub_port}] - Recieved data point {count}")

            if data is not None:
                pub.send(data, copy=False)
                sys.stdout.write(f" - Sending data point {count}\n")
                sys.stdout.flush()
                last_data = data
                continue
            last_time = millis()

        except KeyboardInterrupt as e:
            print("closing zmq")
            context.close()

        except Exception as e:
            last_time = millis()
            continue



if __name__ == "__main__":

    mp.set_start_method('spawn')
    # spirit publishes 5555 and mercury reads 5557
    # gamer gui publishes 5558, spirit reads 5556
    data_server = mp.Process(target = Handler, args= (5555, 5557))
    command_server = mp.Process(target = Handler, args =(5558, 5556))
    data_server.start()
    command_server.start()