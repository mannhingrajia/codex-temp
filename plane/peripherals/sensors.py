import json
import random
import time
from time import sleep
from pathlib import Path
import logging
import sys
from queue import Queue
import serial
import traceback

sys.path.append(str(Path(__file__).resolve().parent.parent))
from utilities.config import Config
from fake_data.fake_flight_data_generator import fake_data_generator
from peripherals.filter import KalmanFilter
from numpy import pi
from math import atan2, asin


def quat_to_ypr(q):
    yaw = (
        180
        / pi
        * atan2(
            2.0 * (q[0] * q[1] + q[3] * q[2]),
            q[3] * q[3] + q[0] * q[0] - q[1] * q[1] - q[2] * q[2],
        )
    )
    pitch = 180 / pi * -asin(2.0 * (q[0] * q[2] - q[3] * q[1]))
    roll = (
        180
        / pi
        * atan2(
            2.0 * (q[3] * q[0] + q[1] * q[2]),
            q[3] * q[3] - q[0] * q[0] - q[1] * q[1] + q[2] * q[2],
        )
    )
    return [yaw, pitch, roll]


class Sensors:
    def __init__(self, sensor_queue, data_folder=None, timeout=0.1):
        # set logging level to info
        logging.basicConfig(level=logging.INFO)
        logging.info("initing Sensors")
        self.config = Config()
        self.buf = bytearray()

        self.port = self.config.sensors["port"]
        self.baud = self.config.sensors["baud"]
        self.delay = self.config.sensors["delay"]
        logging.info("Initing serial")
        self.s = serial.Serial(self.port, self.baud)
        self.fake = False
        self.generator = None
        self.data_folder = data_folder
        self.timeout = timeout
        self.data_keys = ["alt", "lat", "lon", "time", "pitch", "roll", "yaw"]
        self.sensor_queue = sensor_queue

        # if self.config.sensors["use_filter"]:
        #     self.filter = KalmanFilter()
        logging.info("Starting test reading")
        try:
            junk = self.read_dict()
            logging.info("Sensor Board connection successful.")
        except Exception as e:
            logging.info("Sensor Board connection failed, using fake data.")
            self.fake = False  # normally true but fake for competition
        self.altitude_offset = 0.0
        self.calibrate_altitude()

    def read_line(self):
        i = self.buf.find(b"\n")
        if i >= 0:
            r = self.buf[: i + 1]
            self.buf = self.buf[i + 1 :]
            return r
        while True:
            i = max(1, min(2048, self.s.in_waiting))
            data = self.s.read(i)
            i = data.find(b"\n")
            if i >= 0:
                r = self.buf + data[: i + 1]
                self.buf[0:] = data[i + 1 :]
                return r
            else:
                self.buf.extend(data)

    def read_dict(self):
        while True:
            try:
                all_data: dict = json.loads(self.read_line().decode())
                our_data: dict = {key: all_data[key] for key in self.data_keys}
                return our_data
            except Exception as e:
                print("Ignoring this exception")
                traceback.print_exc()

    def read_data(self):
        data = self.read_dict()
        # if self.config.sensors["use_filter"]:
        #     data = self.filter.filter_data(data)

        # time in ms
        data["time"] = round(time.time_ns() / 1_000_000 - self.delay)

        if self.data_folder is not None:
            with open(self.data_folder / "flight_data.txt", "a") as f:
                f.write(json.dumps(data) + "\n")
        data["alt"] -= self.altitude_offset
        return data

    def read_in_thread(self):
        while True:
            data = self.read_data()
            self.sensor_queue.put(data)

    def calibrate_altitude(self, samples=20):
        print("Calibrating altitude")
        alt_sum = 0.0
        if self.fake:
            for i in range(samples):
                alt = next(self.generator)[2]  # gets generated altitude value in feet
                alt_sum += alt
        else:
            for i in range(samples):
                data = self.read_data()
                alt_sum += data["alt"]
        self.altitude_offset = alt_sum / samples  # altitude offset in ft
        print("Done calibrating altitude")


if __name__ == "__main__":
    sensor_queue = Queue()
    sensors = Sensors(sensor_queue)
    for i in range(5):
        print(sensors.read_data())
