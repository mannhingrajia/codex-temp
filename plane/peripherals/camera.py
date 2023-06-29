import threading
import cv2
from datetime import date, datetime
import os
from ..utilities.helpers import millis, fake_data_gen, print_to_ascii


class Camera:
    def init_camera(self, sensors_config, fake=False):
        """
        Sets up opencv video output by checking the config
        """
        self.fake = fake
        self.test_images = []

        if sensors_config["use_camera"]:
            video_source = sensors_config["camera_source"]

        else:
            video_file = sensors_config["video_file"]
            plane_py_dir = os.path.dirname(os.path.abspath(__file__))
            video_source = os.path.join(plane_py_dir, video_file)

        # peripheral setup
        self.cap = cv2.VideoCapture(video_source)

        t = threading.Thread(target=self.read_image)
        t.start()

        datetime.sleep(1.0)

    def read_image(self, sensors_config, devel_config):
        if self.fake:
            return self.read_fake()
        """
        Reads the video source and tries to save it to file
        """
        ret, frame = self.cap.read()

        if not ret and not sensors_config["use_camera"]:
            # loop video if not a webcam
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

        elif ret and sensors_config["use_camera"]:
            # save data if we were using an actual camera
            if not cv2.imwrite(f"{self.data_directory}/{self.count}.jpg", frame):
                self.log("Error saving image to disk")

        else:
            self.log(
                "Error reading physical camera: Check the config or wiring", error=True
            )

        if devel_config["show_images"]:
            display = cv2.resize(frame, dsize=tuple(sensors_config["display_size"]))
            cv2.imshow(f"Camera", display)
            cv2.waitKey(1)

        if devel_config["show_ascii"]:
            display = cv2.resize(frame, dsize=tuple(sensors_config["display_size"]))
            print_to_ascii(display)

        return frame

    # What we doing here boss?
    def read_fake(self):
        if not self.test_images:
            raise ValueError("No test images have been set")

        for img in self.test_images:
            frame = cv2.imread(img)
            yield frame

    def add_test_image(self, img_path):
        self.test_images.append(img_path)
