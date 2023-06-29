#! /usr/bin/env python3

import argparse
import socket
import cv2
import zmq
import bson
import json
import time
import numpy as np
import serial
import sys
import os
from threading import Thread
from utilities.helpers import CONSTANTS, zapdos_call, millis, fake_data_gen
import pigpio
import multiprocessing as mp
from utilities.vision import analyze_frame

quit_flag = False

use_rasp_pi_ip = True
use_fake_vid = True


jpeg_quality = 80
# img_scale = 1
ap = argparse.ArgumentParser()
ap.add_argument(
    "-ip",
    type=str,
    required=False,
    default="10.0.0.5",
    help="IP address of the server to which the Plane will connect",
)
ap.add_argument(
    "-port",
    type=str,
    required=False,
    default="COM9",
    help="COM port that the data collector is plugged into",
)
ap.add_argument(
    "-debug",
    type=bool,
    required=False,
    default=False,
    help="Set to true if you want to see the opencv preview",
)
ap.add_argument(
    "-cam",
    type=bool,
    required=False,
    default=False,
    help="Set to true if you want to use a live camera feed",
)
ap.add_argument(
    "-collect",
    type=bool,
    required=False,
    default=False,
    help="Set to true if you want to collect real data from the serial port",
)
ap.add_argument(
    "-save",
    type=bool,
    required=False,
    default=True,
    help="Set to true if you want to save the recorded video",
)

args = ap.parse_args()
frequency = 5  # hertz, data accumulation rate

vid_cap = (
    0 if args.cam else "test_0.mp4"
)  # use webcam or a video depending on the webcam flag
cap = cv2.VideoCapture(vid_cap)
if not cap.isOpened():
    print("[Plane] - ur an idiot")


class Plane(Thread):
    def __init__(self):
        Thread.__init__(self)
        if use_rasp_pi_ip:
            self.ip = "*"
            self.groundip = "192.168.4.8"
        else:
            self.ip = socket.gethostbyname(socket.gethostname())
            self.groundip = self.ip
        self.data_pub_port = (
            5555  # these first two are mirrored from Dash, since they are pub sub pairs
        )
        self.data_sub_port = 5554
        self.plane_sub_address = f"tcp://{self.groundip}:{self.data_sub_port}"
        self.plane_pub_address = f"tcp://{self.ip}:{self.data_pub_port}"
        print(f"Publishing to {self.plane_pub_address}")
        print(f"Subscribing to {self.plane_sub_address}")

    def stop(self):
        self.running = False

    def run(self):
        vid_cap = (
            "test_0.mp4" if use_fake_vid else 0
        )  # use webcam or a video depending on the webcam flag
        cap = cv2.VideoCapture(vid_cap)

        global quit_flag
        context = zmq.Context()

        # Plane subscriber socket (listen for PADA drop command)
        plane_sub = context.socket(zmq.SUB)
        plane_sub.connect(self.plane_sub_address)
        plane_sub.setsockopt(zmq.SUBSCRIBE, b"")  # accept any bytes in this subscriber
        # plane publisher socket (send flight data)
        plane_pub = context.socket(zmq.PUB)
        plane_pub.bind(self.plane_pub_address)
        context.setsockopt(zmq.LINGER, 1)
        print(f"[Plane] - Sockets done initializing")
        fake_data = False

        # Serial reader
        ser = None
        try:
            ser = serial.Serial(CONSTANTS.SERIAL_PORT, baudrate=115200, timeout=0)
        except Exception as e:
            print(f"[Plane] - Error opening serial port: {e}")
            fake_data = True

        # Servo Init
        try:
            self.move_servos(CONSTANTS.COMMON_CLOSE, CONSTANTS.UNIQUE_CLOSE)
        except Exception as e:
            print(f"[Plane] I don't think I'm being run on a pi")

        # Multiprocessing setup
        mp.set_start_method("spawn")

        # We use a text file to communicate between the PADA and this script as
        # the pada code is called in Python 2.7, and this process does not allow
        # for Queue objects to be passed through (not serializable)

        # Convince ourselves auto is False
        with open("auto.json", "w", encoding="utf-8") as f:
            json.dump({"auto": False}, f, ensure_ascii=False, indent=4)

        # Final setup
        time.sleep(1.0)
        last_time = millis()
        count = 0
        pada_initing = False

        print("[Plane] - Starting\n\n")

        # Working loop
        while cap.isOpened():
            # 1. Get new image from camera
            # 2. Get new data from sensors
            # 3. Send images and data to ground
            # 4. Receive commands from ground

            # Keep things running at 1ms increments, for consistency.
            if millis() - last_time > 100:
                data = None
                # Actual code
                if not fake_data:
                    sensor_data = ser.readline().decode("utf-8", errors="replace")
                    sensor_data.rstrip("\n").rstrip("\r")

                    # Split input string into a list of strings, and pack into a dictionary sequentially.
                    # It is up to us to make sure the input data is formatted the same as DATA_DICT
                    if sensor_data:
                        data_list = sensor_data.split(",")

                        data = CONSTANTS.DATA_DICT
                        for i, type in enumerate(data.keys()):
                            data[type] = data_list[i]

                else:
                    # Send Noise
                    data = fake_data_gen(count)
                ret, frame = cap.read()
                if not ret and use_fake_vid:
                    # loop video if not a webcam
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                if frame is None:
                    break

                vision_res = analyze_frame(frame)
                data["target_dist"] = vision_res  # None or a number
                data["id"] = count
                data["time"] = millis()
                count += 1

                # BSONerize it
                bson_data = bson.dumps(data)

                # Send data
                plane_pub.send(bson_data)

                sys.stdout.write("\r")
                sys.stdout.write(f"[Plane] - Sent data point {count}")
                sys.stdout.flush()

                # Receive GPS data and drop command
                # NOBLOCK and try/except is so recv() doesn't wait until a message arrives
                # If it did wait, this would basically be a REQ/REP pattern

                # Once we recieve a GPS position thats not (0,0), we start the initialization process of the PADA.

                if not pada_initing:
                    try:
                        pada_message = plane_sub.recv(flags=zmq.NOBLOCK)

                        if pada_message:
                            message = bson.loads(pada_message)

                            if message["longitude"] != 0 and message["latitude"] != 0:
                                pada_initing = True

                                self.set_drop_location(message)
                                # Don't run this multiple times please
                                zapdos = mp.Process(target=self.pada_init)
                                zapdos.start()

                        last_time = millis()

                    except Exception as e:
                        last_time = millis()
                        continue

                # We'll wait for the pada to be done, then we can release the servos.
                else:
                    if self.check_auto():
                        print("[Plane] - Releasing PADA")
                        pada_initing = False

                        # Release servos in a separate process so we don't block the main loop
                        release = mp.Process(target=self.release())
                        release.start()

                    last_time = millis()

    def move_servos(self, common, unique):
        # Init
        pwm = pigpio.pi()
        pwm.set_mode(CONSTANTS.COMMON_PIN, pigpio.OUTPUT)
        pwm.set_mode(CONSTANTS.UNIQUE_PIN, pigpio.OUTPUT)

        pwm.set_PWM_frequency(CONSTANTS.COMMON_PIN, pigpio.OUTPUT)
        pwm.set_PWM_frequency(CONSTANTS.UNIQUE_PIN, pigpio.OUTPUT)

        # Move servos
        pwm.set_servo_pulsewidth(CONSTANTS.COMMON_PIN, common)
        pwm.set_servo_pulsewidth(CONSTANTS.UNIQUE_PIN, unique)

        # Turn off
        pwm.set_PWM_dutycycle(CONSTANTS.COMMON_PIN, 0)
        pwm.set_PWM_dutycycle(CONSTANTS.UNIQUE_PIN, 0)
        pwm.set_PWM_frequency(CONSTANTS.COMMON_PIN, 0)
        pwm.set_PWM_frequency(CONSTANTS.UNIQUE_PIN, 0)

    def release(self, wait=3):
        # Please run this in a separate process to not bog up data acquisition
        self.move_servos(CONSTANTS.COMMON_OPEN, CONSTANTS.UNIQUE_OPEN)
        time.sleep(wait)
        self.move_servos(CONSTANTS.COMMON_CLOSE, CONSTANTS.UNIQUE_CLOSE)

    def pada_init(self):
        os.system("bash zapdos.sh")

    def set_drop_location(self, data: dict = None):
        with open("data.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def check_auto(self):
        with open("auto.json", "r") as f:
            auto = json.load(f)["auto"]
        return auto


if __name__ == "__main__":
    plane = Plane()
    plane.start()
