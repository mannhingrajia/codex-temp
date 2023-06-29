# Author: Andrew Chen and Kevin Lin
# https://paypal.me/andrewyc?country.x=CA&locale.x=en_US

"""
This script is a fake groundstation that runs on any computer. The competition implementation will be integrated into DASH.

The BSON read from this script will be parsed and packed into a dict. A drop command will be sent to the server to drop the PADA.
All of this will be using a ZMQ sockets in a publish-subscribe pattern. Both the publisher and subscriber of this script will be connected to
the server IP, as it is the only on exposed to the world.

  PRIVATE                      144.126.213.3                          PRIVATE
  [Plane] -> Flight data  -> [   Data Handler  ] -> Flight data  -> [DASH/Ground]
          <- Drop command <- [ Command Handler ] <- Drop command <-

"""

import zmq
import bson
import time
import numpy as np
import serial
import sys
from threading import Thread
from utilities.helpers import CONSTANTS, millis


class Ground(Thread):
    def __init__(self):
        Thread.__init__(self)

    def stop(self):
        self.running = False

    def run(self):
        global quit_flag
        context = zmq.Context()

        # Plane subscriber socket (listen for PADA drop command)
        ground_sub = context.socket(zmq.SUB)
        sub_address = f"tcp://{CONSTANTS.SERVER_IP}:{CONSTANTS.GROUND_SUB_PORT}"
        pub_address = f"tcp://{CONSTANTS.SERVER_IP}:{CONSTANTS.GROUND_PUB_PORT}"
        print(f"Publishing to {pub_address}")
        print(f"Subscribing to {sub_address}")
        ground_sub.connect(sub_address)  # SAME AS ground_pub!!!
        ground_sub.setsockopt(zmq.SUBSCRIBE, b"")  # accept any bytes in this subscriber

        # Plane publisher socket (send flight data)
        ground_pub = context.socket(zmq.PUB)
        ground_pub.connect(pub_address)
        context.setsockopt(zmq.LINGER, 1)

        print(f"[Ground] - Sockets done initializing")

        time.sleep(1.0)
        last_time = millis()

        print("[Ground] - Starting")

        # Working loop
        while True:
            # 1. Read from subscriber socket and unpack the BSON object
            # 2. Check if drop is requested
            # 3. Form a command to send to the server
            # 4. Send the command to the server

            # Keep things running at 1ms increments, for consistency.
            if millis() - last_time > 100:
                command = {"command": True}
                bson_command = bson.dumps(command)
                ground_pub.send(bson_command)

                # Actual code
                try:
                    data = ground_sub.recv(flags=zmq.NOBLOCK)
                    if data is not None:
                        # Unpack the BSON object
                        data = bson.loads(data)

                        delay = millis() - data["time"]

                        sys.stdout.write("\r")
                        sys.stdout.write(
                            f"[Ground] - Recieved data point {data['id']} - Delay: {delay}ms"
                        )
                        sys.stdout.flush()

                        continue

                    # If there is no message, send the last message. This can be improved in the future to predict the trajectory
                    # pub.send(last_data)
                    last_time = millis()
                except Exception as e:
                    last_time = millis()
                    continue


if __name__ == "__main__":
    ground = Ground()
    ground.start()
