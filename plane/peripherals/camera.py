import os
import sys
import cv2
import logging
import imutils
from copy import copy
from datetime import datetime
from pathlib import Path
import time
import atexit
import getpass
import sys
import numpy as np
from threading import Event
from collections import deque

try:
    from picamera2 import Picamera2, Preview
except ImportError:
    print("I hope this isn't running on the raspberry pi lol")

sys.path.append(str(Path(__file__).resolve().parent.parent))
from utilities.config import Config

JPEG_QUALITY = 50


def add_name_to_image(image):
    user_name = getpass.getuser()
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.5
    font_color = (255, 255, 255)
    font_thickness = 1

    text_position = (0, 15)

    cv2.putText(
        image,
        user_name,
        text_position,
        font,
        font_scale,
        font_color,
        font_thickness,
    )


def load_calibration_data():
    cwd = Path(__file__).resolve().parent / "calibration_data.npz"
    calibration_data = np.load(cwd)
    return calibration_data["mtx"], calibration_data["dist"]


class Camera:
    def __init__(self, data_folder, zmq_queue: deque):
        self.config = Config()
        self.use_camera = self.config.camera["use_camera"]
        self.show_images = self.config.camera["show_images"]
        self.image_format = self.config.img_format
        self.display_size = self.config.camera["display_size"]
        self.delay = self.config.camera["delay"]
        self.data_folder = data_folder
        self.image_count = 0
        self.zmq_queue: deque = zmq_queue

        if self.use_camera:
            camera_source = self.config.camera["camera_source"]
            self.cap = cv2.VideoCapture(camera_source)
            # self.cap = Picamera2()
            # self.mtx, self.dist = load_calibration_data()
            # camera_config = self.cap.create_still_configuration(
            #     main={"size": (960, 540)}
            # )
            # self.cap.configure(camera_config)
            # self.cap.start()
        else:
            camera_source = str(
                Path(__file__).resolve().parent.parent
                / self.config.camera["video_file"].lower()
            )
        atexit.register(self.dispose)

    def read_image(self):
        ret, frame = self.cap.read()
        # frame = cv2.undistort(frame, self.mtx, self.dist, None, self.mtx)

        # Loop fake video if not a webcam
        if not ret and not self.use_camera:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()
            if not ret:  # if we still can't read the frame, problem with video file
                logging.error("Error reading fake video file.")
                sys.exit(1)

        # Save data if we were using an actual camera
        # if self.use_camera:
        #     if ret and self.image_count % 10 == 0:
        #         logging.info(f"Reading image {self.image_count}")
        #         save_ret = cv2.imwrite(
        #             f"{self.data_folder}/{self.image_count}.jpg", frame
        #         )
        #         if not save_ret:
        #             logging.info("Error saving image to disk.")
        #     else:
        #         logging.error("Error reading image from camera.")

        # else:  # using fake data instead of real camera
        #     if self.image_count % 100 == 0:
        #         logging.info(f"Reading fake image {self.image_count}")

        # if self.show_images:
        #     display = cv2.resize(frame, dsize=tuple(self.display_size))
        #     cv2.imshow(f"Camera", display)
        #     cv2.waitKey(1)

        # Resize image from 1080x1920p to 540x960p
        frame = imutils.resize(frame, width=384)

        # if not self.use_camera:
        #     # add name to image, so we know who is using the server
        #     pass
        #     # add_name_to_image(frame)

        # Jpegify image
        ret, jpg_buffer = cv2.imencode(
            ".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY]
        )

        img_data = copy(self.image_format)
        img_data["image"] = jpg_buffer.tolist()
        img_data["timestamp"] = round(time.time_ns() / 1000000 - self.delay)
        self.image_count += 1

        return img_data

    def read_image_into_queue_async(self, stop_event: Event):
        while not stop_event.is_set():
            image_data = self.read_image()
            self.zmq_queue.append(image_data)

    def dispose(self):
        # Release unmanaged resources
        cv2.destroyAllWindows()


if __name__ == "__main__":
    cam = Camera("./")

    while True:
        try:
            image = cam.read_image()
            print(image["timestamp"])
        except Exception as e:
            print(e)
