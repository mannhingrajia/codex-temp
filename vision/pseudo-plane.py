#! /usr/bin/env python3

# This python script is used when you want to run things from your OWN computer instead of the 
# raspberry pi, 

from itertools import count
import cv2
import zmq
import imagezmq
import argparse
import bson
import time
from threading import Thread
import random
import socket
from pynput import keyboard
import serial

quit_flag = False
use_rasp_pi_ip = False
jpeg_quality = 80
frequency = 20  # hertz, data accumulation rate
collect = False

cap = cv2.VideoCapture("test_0.mp4")

if not cap.isOpened():
    print("[Plane] - ur an idiot")


class Plane(Thread):
    def __init__(self, lat_0, lon_0, vel):
        Thread.__init__(self)

        # all initial data here would actually be collected by a sensor
        # we are creating a fake plane here 

        self.ip = "*"
        self.groundip = "localhost"

        # texas baby
        self.lat_0 = lat_0
        self.lon_0 = lon_0
        self.vel = vel

        # calculate how many "meters" to move each frame
        # 1/30 = seconds between each frame, multiply by given velocity to get distance in m, convert to GPS increment

        print(f"Moving {1/30*vel} meters per frame")
        inc = 0.00000024515 # [degree/m]

        self.inc = 1/30 * vel * inc
        

    def stop(self):
        self.running = False

    def run(self):

        global quit_flag

        context = zmq.Context()

        # plane subscriber socket (listen for PADA drop)
        plane_sub = context.socket(zmq.SUB)
        plane_sub.connect(f"tcp://{self.groundip}:5554")
        plane_sub.setsockopt(zmq.SUBSCRIBE, b"")  # accept any bytes in this subscriber

        # plane publisher socket (send flight data)
        plane_pub = context.socket(zmq.PUB)
        plane_pub.bind(f"tcp://{self.ip}:5555")
        context.setsockopt(zmq.LINGER, 1)

        # image sender, using a specialized zmq package for images
        image_socket = imagezmq.ImageSender(
            connect_to=f"tcp://{self.ip}:5550", REQ_REP=False
        )

        # get dimensions
        _, frame = cap.read()
        h, w, _ = frame.shape

        print(f"[Plane] - Initializing camera - dimensions: {h}x{w}")
        time.sleep(1.0)

        print("[Plane] - Plane ready")
    
        count = 0

        # Working loop
        while cap.isOpened():

            # 1. Get new image from camera
            # 2. Get new data from sensors
            # 3. Send images and data to ground
            # 4. Receive commands from ground

            if cv2.waitKey(1) & 0xFF == ord("q") or quit_flag:
                break
            
            data = {
                    "id": count,
                    "altitude": 14.2729 + random.randrange(-5, 5),
                    "velocity": self.vel + random.randrange(-1, 1),
                    "latitude": self.lat_0 + self.inc*count,
                    "longitude": self.lon_0,
                    "pitch": random.randrange(-5, 5),
                    "roll": random.randrange(-5, 5),
                    "yaw": random.randrange(-5, 5),
                    "time": time.time(),
                }

            # Gather new image
            ret, frame = cap.read()

            if not ret:
                break

            # jpeg the frame to speed up pipeline
            ret_code, jpg_buffer = cv2.imencode(
                ".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), jpeg_quality]
            )

            # BSONerize it
            bson_data = bson.dumps(data)

            # Send data
            image_socket.send_jpg("Kyogre", jpg_buffer)
            plane_pub.send(bson_data)
            print(f"[Plane] - Sent data and frame {data['id']}")

            # Receive GPS data and drop command and receive
            # NOBLOCK and try/except is so recv() doesn't wait until a message arrives
            # If it did wait, this would basically be a REQ/REP

            count += 1
            # print(1/frequency)
            # time.sleep(1 / frequency)
            
            cv2.imshow("frame", frame)

            try:
                pada_message = plane_sub.recv(flags=zmq.NOBLOCK)
                if pada_message:
                    message = bson.loads(pada_message)
                    if message["command"]:
                        print("DROPPED PADA")
                        continue
                        # PADA DROP

            except Exception:
                continue

        cap.release()
        exit(0)


# handy little function to leave the program without having to close your terminal
def on_press(key):
    global quit_flag

    if key.char == "q":
        quit_flag = True


if __name__ == "__main__":
    # plane = Plane(args["server_ip"])

    lat = 32.7554883
    lon = -97.3307658
    vel = 12.192 # [m/s] equivalent to 40 [ft/s]

    plane = Plane(lat, lon, vel)
    plane.start()

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()
