import serial
import serial.tools.list_ports
import time
import sys
from pathlib import Path
import json
import logging

sys.path.append(str(Path(__file__).resolve().parent.parent))
from utilities.config import Config


def detect_radio_port():
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if "FT23" in port.description:
            logging.info(f"Detected Radio on port {port.device}")
            return port.device
    logging.warning(f"Did not detect any FT Radio, using default")
    return None


class Radio:
    def __init__(self):
        self.config = Config()
        self.buf = bytearray()
        detected_port = detect_radio_port()
        self.port = (
            self.config.radio["port"] if detected_port is None else detected_port
        )
        self.baud = self.config.radio["baud"]
        try:
            self.s = serial.Serial(self.port, self.baud, timeout=0)
            logging.info("Radio connection successful.")
        except Exception as e:
            print(e)
            logging.info("Radio connection failed. Womp Womp")

    def send_data(self, data):
        if isinstance(data, dict):
            data = json.dumps(data)
        byte_data = (data + "\n").encode("utf-8")
        self.s.write(byte_data)

    def read_line(self, attempts=1):
        i = self.buf.find(b"\n")
        if i >= 0:
            r = self.buf[: i + 1]
            self.buf = self.buf[i + 1 :]
            return r
        for _ in range(attempts):
            i = max(1, min(2048, self.s.in_waiting))
            data = self.s.read(i)
            i = data.find(b"\n")
            if i >= 0:
                r = self.buf + data[: i + 1]
                self.buf[0:] = data[i + 1 :]
                return r
            else:
                self.buf.extend(data)

    def read_data(self, attempts=10):
        try:
            return self.read_line().decode()
        except Exception as e:
            # return {"type": "force_drop"}
            pass


if __name__ == "__main__":
    radio = Radio()
    while True:
        radio.send_data({"balls": 1})
    # i = 0
    # while True:
    #     print(i)
    #     print(radio.read_data())
    #     i += 1
