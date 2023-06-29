import cv2, imutils, socket
import time
import numpy as np
import time
import base64


class PlanePub:
    # @TODO throw these in a config file
    BUFF_SIZE = 65536
    DATA_SUB_PORT = 5554
    IMAGE_SUB_PORT = 5550

    MAX_IMAGE_BUFFER = 100
    MAX_DATA_BUFFER = 1000
    MAX_DESYNC = (
        0.2  # we can play with this i dodnt know how to do the math to optimize it
    )
    JPEG_QUALITY = 80

    def __init__(self):
        # ----- DATA TRANSMISSION SOCKET ---------- #
        if use_rasp_pi_ip:
            ip = "*"
            groundip = "192.168.4.8"
        else:
            ip = socket.gethostbyname(socket.gethostname())
            groundip = ip
        self.data_pub = context.socket(zmq.PUB)
        self.data_pub.bind(f"tcp://{ip}:{DATA_SUB_PORT}")
        context.setsockopt(zmq.LINGER, 1)

        # ----- IMAGE TRANSMISSION SOCKET ---------- #
        self.image_pub = imagezmq.ImageSender(
            connect_to=f"tcp://*:{IMAGE_SUB_PORT}", REQ_REP=False
        )

        # FIFO queues of images to send (pop from the front)
        # images get stored as an (ordered since 3.6) dictionary, where keys are timestamps
        #
        self.image_buffer = {}
        self.data_buffer = []

    def queue_image(self, image, timestamp):
        """Add image to queue and remove the first one if buffer is full"""
        self.image_buffer.update({timestamp: image})
        if len(self.image_buffer) >= MAX_IMAGE_BUFFER:
            self.image_buffer.pop(0)

    def queue_data(self, data):
        """Add data to queue and remove the first one if buffer is full"""
        self.data_buffer.append(data)
        if len(self.data_buffer) >= MAX_DATA_BUFFER:
            self.data_buffer.pop(0)

    def send(self):
        """
        Reads from the queues to try and find matching data-image pairs,
        and sends them, async or something i hope

        NOTE: we may want to switch to a system where we always send data if available, and add image when available
        """

        if len(self.data_buffer) >= 0:
            # find closest image timestamp
            data_dict = self.data_buffer.pop(0)
            data_timestamp = data_dict["timestamp"]
            image_timestamps = self.image_buffer.keys()
            image_timestamp = self._find_closest_timestamp(
                data_timestamp, image_timestamps
            )
            desync = data_timestamp - image_timestamp
            print(f"desync of: {desync}")
            if desync >= MAX_DESYNC:
                continue

            image = self.image_buffer[image_timestamp]
            # remove all images including and BEFORE this one
            self.image_buffer = {
                timestamp: key
                for timestamp, key in self.image_buffer
                if timestamp >= image_timestamp
            }

            ret_code, jpg_buffer = cv2.imencode(
                ".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY]
            )
            self.image_pub.send_jpg("kyogre", jpg_buffer)
            self.data_pub.send(bson.dumps(data_dict))

    def _find_closest_timestamp(self, timestamp, timestamps):
        return lst[
            min(range(len(timestamps)), key=lambda i: abs(timestamps[i] - timestamp))
        ]

    def _find_image_with_timestamp(self, timestamp):
        """Returns an image from the buffer with the requested timestamp"""
        return [
            image["image"]
            for image in self.image_buffer
            if image["timestamp"] == timestamp
        ][0]


class PlaneSub:
    def __init__(self):
        pass
