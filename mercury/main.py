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

load_dotenv()

use_server = os.environ["use_server"].lower() == "true"
redis_host = os.environ.get("redis_host", "127.0.0.1")

# Handle Ctrl+C while ZMQ is working
signal.signal(signal.SIGINT, signal.SIG_DFL)


def make_ground_sub(server_ip, ground_sub_port):
    sub_address = f"tcp://{server_ip}:{ground_sub_port}"
    context = zmq.Context()
    context.setsockopt(zmq.LINGER, 1)
    ground_sub = context.socket(zmq.SUB)
    if use_server:
        ground_sub.connect(sub_address)
    else:
        ground_sub.bind(sub_address)
    ground_sub.setsockopt(zmq.SUBSCRIBE, b"")
    print(f"Ground Sub connected to {sub_address}")
    return ground_sub


class GroundSub:
    def __init__(self) -> None:
        print("Initializing ground subscriber")
        # mercury is going to keep track of the plane state and PADA altitude, and just send that to Icarus
        # after the PADA is dropped, PADA altitude should remain constant
        self.plane_state = "idle"
        self.pada_dropped = False
        self.pada_altitude_locked = None

        # zmq for receiving data from the plane
        local_ip = "127.0.0.1"
        server_ip = "144.126.213.3"
        ip = server_ip if use_server else local_ip
        ground_sub_port = 5557 if use_server else 5555
        self.ground_sub = make_ground_sub(ip, ground_sub_port)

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

            data = self.ground_sub.recv_json()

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

            elif data_type == "state":
                # if it's a state packet, set a simple variable in redis for Icarus to read (might be changed soon)
                print("Received plane state")
                state = data.get("state")
                print(f"Setting PADA state to {state}")
                if "dropped" in state.lower():
                    self.pada_dropped = True
                self.plane_state = state

            elif data_type == "gps":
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
