import os
import sys
import cv2
import imutils
from copy import copy
from datetime import datetime
import time


class Camera:
    def __init__(
        self,
        peripherals_config,
        devel_config,
        img_data_format,
        data_directory,
        log_file,
        zmq_queue,
    ):
        """Sets up opencv video output by checking the config"""
        self.count = 0  # used for images
        self.peripherals_config = peripherals_config
        self.devel_config = devel_config
        self.image_format = img_data_format
        self.data_directory = data_directory
        self.log_file = log_file
        self.zmq_queue = zmq_queue

        self.use_camera = peripherals_config["use_camera"]
        self.display_size = peripherals_config["display_size"]
        self.show_images = devel_config["show_images"]
        self.video_file = peripherals_config["video_file"]
        self.camera_source = peripherals_config["camera_source"]

        if self.use_camera:
            video_source = self.camera_source
        else:
            plane_py_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            video_source = os.path.join(plane_py_dir, self.video_file)
        self.cap = cv2.VideoCapture(video_source)

    def read_image(self):
        """Reads the video source and tries to save it to file as well"""

        ret, frame = self.cap.read()

        # Loop video if not a webcam
        if not ret and not self.use_camera:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()

        # Save data if we were using an actual camera
        elif ret and self.use_camera:
            save_ret = cv2.imwrite(f"{self.data_directory}/{self.count}.jpg", frame)
            if save_ret:
                self.count += 1
            else:
                self.log("Error saving image to disk")
        elif ret and not self.use_camera:
            self.log("Sent fake image")
        else:
            self.log(
                "Error reading physical camera: Check the config or wiring", error=True
            )

        if self.show_images:
            display = cv2.resize(frame, dsize=tuple(self.display_size))
            cv2.imshow(f"Camera", display)
            cv2.waitKey(1)

        # Resize image from 1080x1920p to 540x960p
        frame = imutils.resize(frame, width=384)

        # Jpegify image
        JPEG_QUALITY = 80
        ret, jpg_buffer = cv2.imencode(
            ".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY]
        )

        # Push img packet to zmq queue
        img_data = copy(self.image_format)
        img_data["image"] = jpg_buffer.tolist()
        img_data["timestamp"] = time.time_ns() // 1000000
        self.zmq_queue.put(img_data)  # to be implemented

    def log(self, message, error=False):
        """Fancier print"""
        message = f"{datetime.now()} [Camera - {(']').ljust(11)} {message}"

        if self.devel_config["debug"] and not error:
            print(message)

        if self.devel_config["errors"] and error:
            print(message)

        with open(self.log_file, "a") as log:
            log.write(message + "\n")

    def dispose_camera(self):
        # release resources used
        self.cap.release()
        cv2.destroyAllWindows()
        sys.exit(0)
