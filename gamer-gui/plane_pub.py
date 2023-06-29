# class to create zmq connection with the plane, allowing us to send commands and change the plane's state

import zmq
import json
from dotenv import load_dotenv

load_dotenv()
import os

use_server = os.environ["use_server"].lower() == "true"
ground_pub_port = 5558 if use_server else 5556
server_ip = "144.126.213.3" if use_server else "127.0.0.1"


class GroundToPlanePub:
    def __init__(self):
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.PUB)
        pub_address = f"tcp://{server_ip}:{ground_pub_port}"
        print(f"Plane Pub publishing to {pub_address}")
        if use_server:
            self.socket.connect(pub_address)
        else:  # can only bind to localhost
            self.socket.bind(pub_address)
        self.context.setsockopt(zmq.LINGER, 1)

    def capture(self):
        self.socket.send_json({"type": "capture"})

    def set_state(self, state):
        if state is None or state == "":
            print("Invalid state")
            return
        self.socket.send_json({"type": "set_state", "state": state})

    def set_target(self, latitude, longitude):
        self.socket.send_json(
            {"type": "set_target", "latitude": latitude, "longitude": longitude}
        )

    def force_drop(self):
        self.socket.send_json({"type": "force_drop"})
