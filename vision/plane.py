#! /usr/bin/env python3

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
    default=True,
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
frequency = 20  # hertz, data accumulation rate

vid_cap = (
    0 if args.cam else "test_0.mp4"
)  # use webcam or a video depending on the webcam flag
cap = cv2.VideoCapture(vid_cap)
if not cap.isOpened():
    print("[Plane] - ur an idiot")


class Plane(Thread):
    def __init__(self, ip=args.ip):
        Thread.__init__(self)
        if use_rasp_pi_ip:
            self.ip = "*"
            self.groundip = "192.168.4.8"
        else:
            self.ip = socket.gethostbyname(socket.gethostname())
            self.groundip = ip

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

        # serial reader
        if args.collect:
            ser = serial.Serial(args.port, baudrate=115200, timeout=0)
        count = 0

        # get dimensions
        _, frame = cap.read()
        h, w, _ = frame.shape

        video_writer = cv2.VideoWriter(
            f"test.mp4", cv2.VideoWriter_fourcc(*"mp4v"), 30, (h, w)
        )

        print(f"[Plane] - Initializing camera - dimensions: {h}x{w}")
        time.sleep(1.0)

        print("[Plane] - Plane ready")

        # Working loop
        while cap.isOpened():
            # 1. Get new image from camera
            # 2. Get new data from sensors
            # 3. Send images and data to ground
            # 4. Receive commands from ground

            if cv2.waitKey(1) & 0xFF == ord("q") or quit_flag:
                break

            if args.collect:
                sensor_data = ser.readline().decode("utf-8", errors="replace")
                sensor_data.rstrip("\n").rstrip("\r")

                if sensor_data:
                    data_list = sensor_data.split(",")

                    data = {
                        "id": count,
                        "altitude": float(data_list[2]),
                        "velocity": float(data_list[3]),
                        "latitude": float(data_list[0]),
                        "longitude": float(data_list[1]),
                        "pitch": float(data_list[4]),
                        "roll": float(data_list[5]),
                        "yaw": float(data_list[6]),
                        "time": time.time(),
                    }
            else:
                data = {
                    "id": count,
                    "altitude": 14.2729 + random.randrange(-5, 5),
                    "velocity": 14.2729 + random.randrange(-5, 5),
                    "latitude": 14.2729 + random.randrange(-5, 5),
                    "longitude": 14.2729 + random.randrange(-5, 5),
                    "pitch": 14.2729 + random.randrange(-5, 5),
                    "roll": 14.2729 + random.randrange(-5, 5),
                    "yaw": 14.2729 + random.randrange(-5, 5),
                    "time": time.time(),
                }
            # Gather new image
            ret, frame = cap.read()
            if not ret and not args.cam:
                # loop video if not a webcam
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            if frame is None:
                break

            # frame = cv2.resize(frame, (w*img_scale, h*img_scale))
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
            time.sleep(1 / frequency)
            # save frame to video, needs to be properly shut down for this to work.
            if args.debug:
                cv2.imshow("frame", frame)

            if args.save:
                if frame:
                    video_writer.write(frame)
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

        video_writer.release()
        cap.release()
        exit(0)


# handy little function to leave the program without having to close your terminal
def on_press(key):
    global quit_flag

    if key.char == "q":
        quit_flag = True


if __name__ == "__main__":
    # plane = Plane(args["server_ip"])
    plane = Plane()
    plane.start()

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()
