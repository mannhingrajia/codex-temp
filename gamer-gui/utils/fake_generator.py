import cv2
import random
import os
import time
from pathlib import Path

default_vid = str(Path("data") / "flyover.mp4")


def generator(vid_cap_device=default_vid):
    """Function that returns frame id, opencv frame"""
    cap = cv2.VideoCapture(vid_cap_device)
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret and vid_cap_device == default_vid:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
        timestamp = time.time_ns() * 1000  # in ms since epoch
        if random.randint(0, 10) == 1:
            yield timestamp, frame
        else:
            yield None, None


def fake_data_gen(count):
    return {
        "altitude": round(min(count / 10, 15) + random.uniform(-0.5, 0.5), 4),
        "pressure": 1.01 + random.uniform(-0.001, 0.001),
        "latitude": round(32.61029 + count / 1000, 4),
        "longitude": round(-97.48494 + count / 1000, 4),
        "bearing": round(random.uniform(-180, 180), 4),
        "pitch": round(random.uniform(-15, 15), 4),
        "roll": round(random.uniform(-15, 15), 4),
        "yaw": round(random.uniform(-15, 15), 4),
        "ax": round(random.uniform(-15, 15), 4),
        "ay": round(random.uniform(-15, 15), 4),
        "az": round(random.uniform(-15, 15), 4),
        "gx": round(random.uniform(-15, 15), 4),
        "gy": round(random.uniform(-15, 15), 4),
        "gz": round(random.uniform(-15, 15), 4),
        "mx": round(random.uniform(-15, 15), 4),
        "my": round(random.uniform(-15, 15), 4),
        "mz": round(random.uniform(-15, 15), 4),
    }


if __name__ == "__main__":
    # to run the fake generator
    # from fake_generator import generator

    gen = generator()
    while True:  # or event loop
        data_dict, image = next(gen)
        # do stuff with data and image
