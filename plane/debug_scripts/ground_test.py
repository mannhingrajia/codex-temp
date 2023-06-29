"""Server, mostly copied from Telemetry repo but with modifications."""
import time
import zmq
import imagezmq
import bson
import json
import threading
import cv2
from threading import Thread
import sys
import numpy as np
import paho.mqtt.client as mqtt
import yaml
from json import JSONEncoder
import json
import ast


class GroundSub:
    def __init__(self) -> None:
        pass

    def read(self):
        # server_ip = "192.168.4.1"
        server_ip = "127.0.0.1"
        ground_sub_port = 5555
        sub_address = f"tcp://{server_ip}:{ground_sub_port}"

        # """Turn on server."""
        context = zmq.Context()
        context.setsockopt(zmq.LINGER, 1)
        ground_sub = context.socket(zmq.SUB)
        ground_sub.connect(sub_address)
        ground_sub.setsockopt(zmq.SUBSCRIBE, b"")

        image = None
        # Connect to MQTT broker
        client = mqtt.Client()
        client.connect("localhost", 1883, 60)
        client.loop_start()

        while True:
            data = ground_sub.recv_json()
            try:
                start = time.time()
                print("Receiving data took: ", time.time() - start)
                #################### MQTT integration stuff #######################
                # JSON obj to be sent to atlas
                atlas_dict = {
                    "longitude": data.get("longitude"),
                    "latitude": data.get("latitude"),
                    "altitude": data.get("altitude"),
                    "image": np.asarray(data.get("image"), dtype="uint8"),
                }

                print(atlas_dict.get("image"))
                image = cv2.imdecode(atlas_dict.get("image"), -1)
                print("Decoding image took: ", time.time() - start)

                # Serializing json and publish to atlas topic
                # atlas_json = json.dumps(atlas_dict, indent = 4)
                # client.publish("topic/atlas", atlas_json)
                ###################################################################

            # except Exception as e:
            #     print(e)
            #     print("Possibly zero length message")
            except KeyboardInterrupt:
                print("Keyboard interrupt")
                break

            if image.any():
                print("here")
                cv2.imshow("Kyogre", image)
                cv2.waitKey(1)

    def encode_image(self, image):
        """Read incoming data as a numpy array"""
        return np.asarray(ast.literal_eval(image), dtype="uint8")


if __name__ == "__main__":
    server = GroundSub()
    server.read()
