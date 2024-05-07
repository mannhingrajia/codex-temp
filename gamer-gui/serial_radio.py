"""
Serial data reading for receiving flight data from the plane and sending commands over serial radio from the plane.
"""
import json
import time
import math

import serial
import redis
import serial.tools.list_ports

from ubcaerodesign.networking import make_zmq_socket
from ubcaerodesign.logging_helper import get_logger

gps_keys = ["alt", "lat", "lon", "time", "pitch", "roll", "yaw"]


class SerialReader:  # from Andrew
    def __init__(self, s):
        self.buf = bytearray()
        self.s = s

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
        try:
            all_data: dict = json.loads(self.read_line().decode())
            our_data: dict = {key: all_data[key] for key in gps_keys}
            return our_data
        except Exception as e:  # unicode
            print(f"Ignoring {e}, don't care didn't ask")
            return None

    def write(self, data):
        self.s.write(data)


def get_ports():
    """
    Get a list of available serial ports.
    Returns:
        List of serial ports, or None if no ports are available.
    """
    serial_ports = serial.tools.list_ports.comports()
    if not serial_ports:
        print("No serial ports available.")
        return None
    return serial_ports


def select_serial_port(ports, preset_port=None):
    """
    Terminal UI for selecting a serial port. If you pass in a valid port name as preset_port, it will be
    selected automatically, so you only have to set it once per computer by changing preset_port.
    """

    if preset_port in [port.device for port in ports]:
        print(f"Successfully found preset port: {preset_port}")
        return preset_port

    elif preset_port is not None:
        print(f"{preset_port} is not a valid serial port: {ports}")

    print("Available serial ports:")
    for idx, port in enumerate(ports, start=1):
        print(f"{idx}: {port.device}")

    selection = input("Enter the number of the serial port you want to use: ")

    try:
        selection = int(selection)
        if 1 <= selection <= len(ports):
            selected_port = ports[selection - 1].device
            print(f"Selected port: {selected_port}")
            return selected_port
        else:
            print("Invalid selection. Please enter a valid number.")
            exit(1)
    except ValueError:
        print("Invalid input. Please enter a number.")
        exit(1)


def setup_serial_redis_logger_zmq(serial_port, baud_rate):
    """Read the function name"""
    # Set timeout arg be low so even if we aren't receiving over serial, we can still send commands to the plane
    ser = serial.Serial(serial_port, baud_rate, timeout=1)
    ser_reader = SerialReader(ser)
    # redis instance to read queue of commands to send
    redis_inst = redis.Redis(
        host="127.0.0.1",
        port=6379,
        decode_responses=True,
        socket_keepalive=True,
        health_check_interval=30,
    )

    # logging_config(log_stream, log_file=None, log_level=logging.INFO, add_handler=None)
    logger = get_logger()

    # zmq publisher to give altitudes to Icarus, see codex/icarus/server.js for the subscriber
    icarus_publisher = make_zmq_socket(
        "127.0.0.1", 6000, "serial_radio", "connect", "pub"
    )
    return ser_reader, redis_inst, logger, icarus_publisher


def read_and_write_serial(serial_port, baud_rate):
    """
    Big ol function run in a process to read and write serial data.
    The way this function works is that it reads over serial forever, but on every pass of the loop, we check
    a redis queue to see if there's any messages to send to the plane. If there are, we send them. Gamer GUI
    is adding to this queue whenever we click a button on Gamer GUI that sends a command to the plane. This, way
    we only need to open the serial connection in this thread, and nowhere else.
    Using a multiprocessing queue (instead of a Redis queue) didn't work because it required pickling the queue which
    didn't work because of thread locks being unpickleable.

    This function also keeps track of the state of the plane; when we send the drop pada command, we freeze the
    PADA altitude that we send to Icarus.
    """
    pada_dropped = False
    pada_altitude_locked = None
    ser, redis_inst, logger, icarus_publisher = setup_serial_redis_logger_zmq(
        serial_port, baud_rate
    )
    redis_inst.delete(
        "serial_send_queue"
    )  # clear radio queue in case there was something from last flight
    received_count = 0
    while True:  # forever loop
        # WRITE: check redis queue to see if there are any commands to send (serial write) to the plane
        while (serial_send := redis_inst.rpop("serial_send_queue")) is not None:
            # serial send is a json string, decode to check if it's a pada drop

            # if we send any pada-dropping commands, set pada_dropped to true
            if "drop" in serial_send.lower():
                logger.info("PADA dropped set to true")
                pada_dropped = True

            # add newline to end of command if it doesn't have one, serial expects newline
            if not serial_send.endswith("\n"):
                serial_send += "\n"
            logger.info(f"Sending command: {serial_send}")
            ser.write(serial_send.encode())

        # READ: read serial data and send it to redis and Icarus
        data_dict = ser.read_dict()
        if data_dict is None:
            continue

        received_count += 1
        if received_count % 50 == 0:
            logger.info(f"Received serial data {received_count}: {data_dict}")

        # add gps data to the stream for gamer gui to read when running graphx algorithm
        lat = data_dict.get("lat")
        lon = data_dict.get("lon")

        # convert from radians to degrees
        data_dict["lat"] = lat * 180 / math.pi
        data_dict["lon"] = lon * 180 / math.pi

        try:
            redis_inst.xadd("gps", data_dict, id=data_dict["time"])
        except redis.exceptions.ResponseError as e:
            logger.error(f"Ignoring redis error: {e}")

        # publish altitude, pada altitude, pada_dropped to icarus via zmq
        altitude = data_dict.get("alt")
        if pada_dropped and pada_altitude_locked is None:
            # the first time we know pada_dropped is true, lock the altitude
            pada_altitude_locked = altitude
        pada_altitude = pada_altitude_locked if pada_dropped else altitude
        icarus_data = {
            "aircraft_alt": altitude * 3.28084,  # meters to feet
            "pada_alt": pada_altitude * 3.28084,
            "pada_dropped": pada_dropped,
            "time": int(time.time() * 1000),
        }
        icarus_publisher.send_json(icarus_data)


if __name__ == "__main__":
    current_ports = get_ports()
    port = select_serial_port(current_ports)
    ser = serial.Serial(port, 57600, timeout=1)
    my_ser = SerialReader(ser)
    received_count = 0
    pada_dropped = False
    pada_altitude_locked = None
    icarus_publisher = make_zmq_socket(
        "127.0.0.1", 6000, "serial_radio", "connect", "pub"
    )
    redis_inst = redis.Redis(
        host="127.0.0.1",
        port=6379,
        decode_responses=True,
        socket_keepalive=True,
        health_check_interval=30,
    )
    redis_inst.set("dropping_pada", False)
    while True:
        # read
        line = my_ser.read_line()
        data_dict = my_ser.read_dict()
        if data_dict is None:
            continue

        received_count += 1
        if received_count % 50 == 0:
            print(f"Received serial data {received_count}: {data_dict}")
        if redis_inst.get("dropping_pada") == "True":
            pada_dropped = True

        # publish altitude, pada altitude, pada_dropped to icarus via zmq
        altitude = data_dict.get("alt")
        if pada_dropped and pada_altitude_locked is None:
            # the first time we know pada_dropped is true, lock the altitude
            pada_altitude_locked = altitude
        pada_altitude = pada_altitude_locked if pada_dropped else altitude
        icarus_data = {
            "aircraft_alt": altitude * 3.28084,  # meters to feet
            "pada_alt": pada_altitude * 3.28084,
            "pada_dropped": pada_dropped,
            "time": int(time.time() * 1000),
        }
        icarus_publisher.send_json(icarus_data)
