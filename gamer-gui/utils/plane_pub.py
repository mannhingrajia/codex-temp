# class to communicate with the plane, using zmq/server or serial, allowing us to send commands and change the plane's state
import os
import multiprocessing
import json

# just networking doesn't work for some reason
from ubcaerodesign.networking import make_zmq_socket

from dotenv import load_dotenv
import redis

# if running with test.py (--local or otherwise), we set remote_server with Popen instead of dotenv
# this ensures test.py without local uses the remote server and test.py --local uses the local server,
# regardless of the .env file. .env should be used when running without test.py.
if "remote_server" not in os.environ:
    load_dotenv()

remote_server = os.environ["remote_server"].lower() == "true"
ground_pub_port = 5558
server_ip = "144.126.213.3"


class ServerGroundToPlanePub:
    def __init__(self):
        """
        Publish commands from ground to server to plane. If using remote server, connect to it, otherwise connect to
        localhost, where Docker server is listening.
        Read our ZMQ Docs: https://docs.google.com/document/d/1J_Gdc7iPWV1LekobKUTpKMzVt-vNSunPHbohVICuwz4/edit
        """
        if remote_server:
            self.ground_pub = make_zmq_socket(
                server_ip, ground_pub_port, "gamer-gui", "connect", "pub"
            )
        else:
            self.ground_pub = make_zmq_socket(
                "127.0.0.1", ground_pub_port, "gamer-gui", "connect", "pub"
            )

    def capture(self):
        self.ground_pub.send_json({"type": "capture"})

    def set_state(self, state):
        if state is None or state == "":
            print("Invalid state")
            return
        self.ground_pub.send_json({"type": "set_state", "state": state})

    def set_target(self, latitude, longitude):
        self.ground_pub.send_json(
            {"type": "set_target", "latitude": latitude, "longitude": longitude}
        )

    def force_drop(self):
        self.ground_pub.send_json({"type": "force_drop"})


class SerialGroundToPlane:
    def __init__(self, redis_inst: redis.Redis):
        """
        Subscribe to serial commands from ground to plane. If using remote server, connect to it, otherwise connect to
        localhost, where Docker server is listening.
        """
        self.redis = redis_inst

    def send_dict(self, message):
        self.redis.lpush("serial_send_queue", json.dumps(message))

    def capture(self):
        self.send_dict({"type": "capture"})

    def set_state(self, state):
        if state is None or state == "":
            print("Invalid state")
            return
        self.send_dict({"type": "set_state", "state": state})

    def set_target(self, latitude, longitude):
        self.send_dict(
            {"type": "set_target", "latitude": latitude, "longitude": longitude}
        )

    def force_drop(self):
        self.send_dict({"type": "force_drop"})
