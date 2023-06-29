"""Server, mostly copied from Telemetry repo but with modifications."""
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
import traceback
from multiprocessing import shared_memory
import time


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
        # anything that receives stuff should connect() to pi_ip, anything that sends stuff should bind()s to ip
        # ground publisher, publishing PADA Drop
        context.setsockopt(zmq.LINGER, 1)
        # ground subscriber, subscribing to flight data
        ground_sub = context.socket(zmq.SUB)
        ground_sub.connect(sub_address)
        ground_sub.setsockopt(zmq.SUBSCRIBE, b"")

        # Connect to MQTT broker
        client = mqtt.Client()
        client.connect("localhost", 1883, 60)
        client.loop_start()

        # create Shared Memory image publisher. can't be abstracted to a class, creates exit code -1073741510 (0xC000013A
        w, h = 1920, 1080
        shm = shared_memory.SharedMemory(
            create=True, name="mercury_image_pub", size=w * h * 3
        )
        im = np.ndarray((h, w, 3), dtype=np.uint8, buffer=shm.buf)

        # "Connect" to shared memory image publisher
        # shm_image_pub = SharedMemImagePub()
        while True:
            data = ground_sub.recv_json()
            try:
                #################### MQTT integration stuff #######################
                # JSON obj to be sent to atlas
                atlas_dict = {
                    "longitude": data.get("longitude"),
                    "latitude": data.get("latitude"),
                    "altitude": data.get("altitude"),
                }
                image = np.asarray(data.get("image"), dtype="uint8")
                image = cv2.imdecode(image, -1)
                atlas_json = json.dumps(atlas_dict, indent=4)

                # "Publish" to shared memory image publisher
                im[:] = image

                # Serializing json and publish to atlas topic
                client.publish("topic/atlas", atlas_json)
                ###################################################################

                print("Published")
                time.sleep(2)
            except Exception as e:
                print("Possibly zero length message")
                traceback.print_exc()


if __name__ == "__main__":
    server = GroundSub()
    server.read()
