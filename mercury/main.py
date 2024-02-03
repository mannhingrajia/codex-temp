"""
Reads from the plane or server over ZMQ. Redistributes to many things over Redis pubsub, and also saves to Redis.
"""

import json
import traceback
import signal
import os
import time

import redis
import zmq
from dotenv import load_dotenv

from ubcaerodesign.networking import make_zmq_socket

# if running with python test.py --local, we set remote_server with docker compose instead of dotenv
if "remote_server" not in os.environ:
    load_dotenv()

remote_server = os.environ["remote_server"].lower() == "true"
ground_sub_port = 5557
redis_host = os.environ.get("redis_host", "127.0.0.1")

# Handle Ctrl+C while ZMQ is working
signal.signal(signal.SIGINT, signal.SIG_DFL)


class GroundSub:
    def __init__(self) -> None:
        """
        Subscriber to data from the server. If remote server, connect to its ip, otherwise bind to 0.0.0.0 to listen
        to Docker server.
        Our ZMQ docs: https://docs.google.com/document/d/1J_Gdc7iPWV1LekobKUTpKMzVt-vNSunPHbohVICuwz4/edit
        """
        print("Initializing ground subscriber")
        # mercury is going to keep track of the plane state and PADA altitude, and just send that to Icarus
        # after the PADA is dropped, PADA altitude should remain constant
        self.plane_state = "idle"
        self.pada_dropped = False
        self.pada_altitude_locked = None

        # zmq for receiving data from the plane

        server_ip = "144.126.213.3"
        if remote_server:
            self.ground_sub = make_zmq_socket(
                server_ip, ground_sub_port, "mercury", "connect", "sub"
            )
        else:
            self.ground_sub = make_zmq_socket(
                "0.0.0.0", ground_sub_port, "mercury", "bind", "sub"
            )

        # redis for distributing and saving data
        self.redis = redis.Redis(host=redis_host, port=6379, decode_responses=True)

        # publisher for icarus
        self.context = zmq.Context()
        self.server_publisher_port = (
            6000  # A different port for the server communication
        )
        self.server_publisher = self.context.socket(zmq.PUB)
        self.server_publisher.bind(f"tcp://*:{self.server_publisher_port}")
        print("Initialization complete")

    def read(self):
        img_count = 0
        gps_count = 0
        while True:
            # Optional sleep to control the rate of data generation and sending
            time.sleep(0.1)  # Adjust this to control the rate of data generation

            try:
                data = self.ground_sub.recv_json()
            except UnicodeDecodeError as e:
                print(f"Ignoring Bad JSON: {e}")
                continue

            # check type for img, imu, or gps
            data_type = data.get("type")

            if data_type == "img":
                # if it's an img packet, use redis to pubsub it to ggui
                if img_count % 10 == 0:
                    print(f"Received image {img_count}")
                img_count += 1
                self.redis.publish(
                    "image",
                    json.dumps(
                        {"image": data.get("image"), "time": data.get("timestamp")}
                    ),
                )

            # we don't really do state anymore
            # elif data_type == "state":
            #     # if it's a state packet, set a simple variable in redis for Icarus to read (might be changed soon)
            #     print("Received plane state")
            #     state = data.get("state")
            #     print(f"Setting PADA state to {state}")
            #     if "dropped" in state.lower():
            #         self.pada_dropped = True
            #     self.plane_state = state

            elif data_type == "gps":
                continue  # getting gps from serial in gamer gui process
                # if it's a gps packet, store it in a redis stream for gamer gui to fetch the gps that matches an image
                # in log(n) time, and pubsub it to atlas to display the flight path (might change soon)
                if gps_count % 10 == 0:
                    print(f"Received GPS data {gps_count}")
                gps_count += 1

                # save the gps data to redis
                # get rid of any unnecessary data, error if any missing data
                keys = ["altitude", "latitude", "longitude", "bearing"]
                gps_dict = {key: data[key] for key in keys}
                timestamp = data.get("timestamp")
                self.redis.xadd("gps", gps_dict, id=timestamp)

                # publish altitude, pada altitude, pada_dropped to icarus
                # if PADA is dropped, send the locked altitude
                altitude = data.get("altitude")
                if self.pada_dropped and self.pada_altitude_locked is None:
                    self.pada_altitude_locked = altitude
                pada_altitude = (
                    altitude if not self.pada_dropped else self.pada_altitude_locked
                )
                icarus_data = {
                    "aircraft_alt": altitude,
                    "pada_alt": pada_altitude,
                    "pada_dropped": self.pada_dropped,
                    "time": int(time.time() * 1000),
                }
                self.server_publisher.send_json(icarus_data)

            else:
                print("Bad data type - you shouldn't ever see this.")
                print(data)


if __name__ == "__main__":
    server = GroundSub()
    try:
        server.read()
    except Exception:
        traceback.print_exc()
        print("Ignoring exception and continuing...")
