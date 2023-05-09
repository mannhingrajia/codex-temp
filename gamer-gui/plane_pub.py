# class to create zmq connection with the plane, allowing us to send commands and change the plane's state

import zmq
import json

use_localhost = False
ground_pub_port = 5558
server_ip = "178.128.237.174"
server_ip = "127.0.0.1" if use_localhost else server_ip


class GroundToPlanePub:
    def __init__(self):
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.PUB)
        pub_address = f"tcp://{server_ip}:{ground_pub_port}"
        print(f"Plane Pub publishing to {pub_address}")
        if use_localhost:  # can only bind to localhost
            self.socket.bind(pub_address)
        else:
            self.socket.connect(pub_address)
        self.context.setsockopt(zmq.LINGER, 1)

    def capture(self):
        self.socket.send_json({"type": "capture"})

    def set_state(self, state):
        if state is None or state == "":
            print("Invalid state")
            return
        self.socket.send_json({"type": "set_state", "state": state})

    def set_target(self, latitude, longitude):
        self.socket.send_json({"type": "set_target", "latitude": latitude, "longitude": longitude})

    def force_drop(self):
        self.socket.send_json({"type": "force_drop"})
