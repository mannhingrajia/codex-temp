import json
import random
import time
from time import sleep
from pathlib import Path
import logging
import sys
import serial

sys.path.append(str(Path(__file__).resolve().parent.parent))
from utilities.config import Config
from fake_data.fake_flight_data_generator import fake_data_generator
from peripherals.filter import KalmanFilter


class Sensors:
    def __init__(self, data_folder=None):
        self.config = Config()
        self.buf = bytearray()

        self.port = self.config.sensors["port"]
        self.baud = self.config.sensors["baud"]
        self.s = serial.Serial(self.port, self.baud)
        self.fake = False
        self.generator = None
        self.data_folder = data_folder

        if self.config.sensors["use_filter"]:
            self.filter = KalmanFilter()

        try:
            junk = self.read_dict()
            logging.info("Sensor Board connection successful.")
        except Exception as e:
            logging.info("Sensor Board connection failed, using fake data.")
            self.fake = True
        self.altitude_offset = 0.0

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
                return json.loads(self.read_line().decode())
            except Exception as e:
                print(e)

    def read_data(self):
        data = self.read_dict()
        if self.config.sensors["use_filter"]:
            data = self.filter.filter_data(data)
        data["time"] = time.time_ns() // 1000000

        if self.data_folder is not None:
            with open(self.data_folder / "flight_data.txt", "a") as f:
                f.write(json.dumps(data) + "\n")
        data["alt"] += self.altitude_offset
        return data

    def calibrate_altitude(self, samples=20):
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


if __name__ == "__main__":
    sensors = Sensors()
    while True:
        print(sensors.read_data())
