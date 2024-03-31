#!/usr/local/bin/python3.7
# Author: Andrew Chen
# See: is.gd/hello109

"""
This script runs on a VPS and simply handles data flow between the plane and ground. It does this by
running two processes, one that listens for data from the plane and one that listens for data from the ground.
"""

import zmq


import multiprocessing as mp
import os

from ubcaerodesign.networking import make_zmq_socket


def port_echo(name, sub_port, pub_port, pub_ip="0.0.0.0", local=False):
    """
    Function that endlessly passes data from one node to another.
    Example:
    Reads data from the plane's publisher, and publishes it to the ground's subscriber.
    [Plane: plane_pub] -> [Server: data_sub -> data_pub] -> [Ground: ground_sub]
    Read our ZMQ docs here: https://docs.google.com/document/d/1J_Gdc7iPWV1LekobKUTpKMzVt-vNSunPHbohVICuwz4/edit

    :param str name: Name of the node, for logging purposes
    :param str sub_port: The port to listen on for data
    :param str pub_port: The port to publish data to
    :param str pub_ip: The IP address to publish data to. Can be mercury, or the host IP address, see below. Ignored
                       if local is false.
    :param bool local: Whether to run locally or not. If True, the publisher will connect to the host IP address, which
    is what you need to do when running in Docker. Otherwise, pub binds to 0.0.0.0.

    """
    context = zmq.Context()
    if local:
        # sub binds to 0.0.0.0 by default, but if running locally, pub connects to host ip when communicating out of
        # docker or the service name if communicating inside docker (mercury)
        pub = make_zmq_socket(pub_ip, pub_port, name, "connect", "pub", context=context)
    else:
        # bind to 0.0.0.0 if we're on the server
        pub = make_zmq_socket("0.0.0.0", pub_port, name, "bind", "pub", context=context)
    # sub is actually the same for both local and remote
    sub = make_zmq_socket("0.0.0.0", sub_port, name, "bind", "sub", context=context)

    count = 0
    while True:
        # Try to receive a message from the plane every 10 ms
        try:
            data = sub.recv()
            count += 1

            # The count we print here is not accurate as we never unpack the BSON object to grab the id.

            if data is not None:
                pub.send(data, copy=False)
                if count % 10 == 0:
                    print(f"{name} - Received and sent data point {count}", flush=True)

        except KeyboardInterrupt as e:
            print("closing zmq")
            context.close()

        except Exception as e:
            continue


if __name__ == "__main__":
    # check for docker compose local flag. Do this instead of dotenv cuz don't need to run server if remote_server=true
    local = "local" in os.environ

    mp.set_start_method("spawn")
    # plane publishes 5555, server echoes to 5557, gamer gui reads 5557
    # gamer gui publishes 5558, server echoes to 5556, plane reads 5556

    # fmt: off
    # send data from plane to ground
    print(f"Host ip is {os.environ.get('host_ip')}, local is {local}")
    data_server = mp.Process(  # publish to gamer gui if local. Otherwise, 0.0.0.0 is used
        target=port_echo, args=("server plane-to-ground", 5555, 5557, os.environ.get("host_ip"), local)
    )
    if local:
        command_server = mp.Process(  # connect to computer's public IP
                target=port_echo, args=("server ground-to-plane", 5558, 5556, os.environ.get("host_ip"), local),
        )
    else:
        command_server = mp.Process(  # bind to 0.0.0.0
                target=port_echo, args=("server ground-to-plane", 5558, 5556)
        )
    # fmt: on

    data_server.start()
    command_server.start()
