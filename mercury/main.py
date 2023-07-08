"""
Reads from the plane or server over ZMQ. Redistributes to many things over Redis pubsub, and also saves to Redis.
"""
import zmq
import json
import redis
import traceback
from dotenv import load_dotenv

load_dotenv()
import os

use_server = os.environ["use_server"].lower() == "true"
redis_host = os.environ.get("redis_host", "127.0.0.1")
import random
import time
import signal

# this is so we can Ctrl+C while ZMQ is waiting for a message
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
        self.redis = redis.Redis(host=redis_host, port=6379, decode_responses=True)
        local_ip = "127.0.0.1"
        server_ip = "144.126.213.3"
        ip = server_ip if use_server else local_ip
        ground_sub_port = 5557 if use_server else 5555
        self.ground_sub = make_ground_sub(ip, ground_sub_port)
        print("Initialization complete")

    def read(self):
        img_count = 0
        gps_count = 0
        while True:
            # read from plane ZMQ
            data = self.ground_sub.recv_json()
            # check type for img, imu, or gps
            data_type = data.get("type")
            if data_type == "img":
                if img_count % 10 == 0:
                    print(f"Received image {img_count}")
                # if img, use redis to pubsub it to ggui and vision
                # also keep a key:value store of an imageid:timestamp for that image for later
                img_count += 1
                self.redis.publish(
                    "image",
                    json.dumps(
                        {"image": data.get("image"), "time": data.get("timestamp")}
                    ),
                )

            elif data_type == "state":
                print("Received plane state")
                state = data.get("state")
                print(f"Setting state in redis: {state}")
                #
                self.redis.set("state", state)

            elif data_type == "gps":
                if gps_count % 10 == 0:
                    print(f"Received GPS data {gps_count}")
                # technically no need to make this new dict, but it's clearer
                gps_dict = {
                    "altitude": data.get("altitude"),
                    "latitude": data.get("latitude"),
                    "longitude": data.get("longitude"),
                    "bearing": data.get("bearing"),
                }
                timestamp = data.get("timestamp")
                # store in a redis stream, which is like a sorted list that any process can access
                self.redis.xadd("gps", gps_dict, id=timestamp)
                self.redis.publish("atlas", json.dumps(gps_dict))
                gps_count += 1

            else:
                print("Bad data type - you shouldn't ever see this.")
                print(data)


if __name__ == "__main__":
    server = GroundSub()
    while True:
        try:
            server.read()
        except Exception:
            traceback.print_exc()
            print("Ignoring exception and continuing...")
