#!/usr/bin/python

# Authors: Many
"""
In the realm of the intangible,
Where thoughts take flight and soar,
We bring form to our creations,
Building aircraft evermore.

With calculations and designs,
We forge our dreams in metal and air,
Engineered to soar beyond the clouds,
Our art, a tribute to man's flair.

The mystery of flight is a symphony,
Of science and spirit intertwined,
A dance of mechanics and magic,
As our machines are made to glide.

And as they take to the sky,
We bask in their graceful allure,
A creation of engineering and art,
An ethereal beauty to endure.

- ChatGPT
"""

import os
import json
import yaml
import traceback
import logging
import sys
from copy import copy
from datetime import datetime
from queue import Queue
from time import sleep
from utilities.states import States, StateMachine
from utilities.helpers import *
from utilities.config import Config
from peripherals.comms import PlanePub, PlaneSub
from peripherals.sensors import Sensors
from peripherals.servos import Servos
from peripherals.radio import Radio
from peripherals.sprite import Pada
from peripherals.camera import Camera
from dotenv import load_dotenv
from pathlib import Path

from ubcaerodesign.networking import get_logger


class Plane:
    def __init__(self):
        # Init config
        self.config = Config()

        # Init plane state
        self.state = (
            States.COLLECT
            if self.config.plane["start_state"].lower() == "collect"
            else States.IDLE
        )

        # Init zmq publishing queue
        self.zmq_queue = Queue()

        # Init logging and comms and makes data logging folder
        self.init_logging()
        self.init_comms()

        # Init sensors, sensor fusion, servos, and camera
        self.sensors = Sensors(self.data_folder)
        self.camera = Camera(self.data_folder)

        self.servos = Servos(self.config.servo) if is_raspberrypi() else None

        if self.sensors.fake:
            self.logger.info("Using randomly generated data, is the Pixhawk connected?")
        if not self.servos:
            self.logger.info("Couldn't connect to GPIO, is this running on a Pi?")

        # Run state machine
        try:
            self.fly()
        except Exception as e:
            self.logger.error(f"Exiting state machine. {e}")
            traceback.print_exc()

    def preflight_checks(self):
        """Calibrate altitude and starting sensor threads"""
        logging.info("Performing preflight checks.")
        # something should go here one day
        logging.info("Preflight check done.")
        #self.sensors.calibrate_altitude()
        # self.sensors.read_data(self.zmq_queue) uhhh
        # self.logger.info("Sensor threads started.")


    def fly(self):
        # Start state machine
        sm = StateMachine(self.state)
        self.logger.info("Starting State Machine.")
        self.preflight_checks()

        target_lat = None
        target_long = None

        # Working loop
        while sm.state != States.STOP:
            # Set self.state to sm.state
            if self.state != sm.state:
                # Push plane state data packet to zmq queue
                self.logger.info("State changed to " + str(sm.state)[7:])
                state_data = copy(self.config.state_format)
                state_data["state"] = str(sm.state)[
                    7:
                ]  # Need to convert to string or else ZMQ can't serialize the data
                state_data["timestamp"] = time.time_ns() // 1000000
                self.zmq_queue.put(state_data)

            self.state = sm.state
            print(self.state)

            # Read ZMQ socket for new commands from ground
            command = self.read_command()

            if self.state == States.IDLE:
                """Just send sensor data, just wait for ground to send start command"""
                if command and command.get("type") == "capture":
                    self.camera.read_image()

            elif self.state == States.COLLECT:
                """Send image + sensor data"""

                # collect
                image_data = self.camera.read_image()
                flight_data = self.sensors.read_data()

                # transmit
                self.zmq_queue.put(image_data)
                self.radio.send_data(flight_data)

                if command and command.get("type") == "set_target":
                    # Target validation, only change state if target != None
                    if command.get("latitude") and command.get("longitude"):
                        target_lat = command.get("latitude")
                        target_long = command.get("longitude")
                        sm.state = States.GPS_AVAIL

            elif self.state == States.GPS_AVAIL:
                """Get GPS coordinates from command and arm PADA"""
                self.logger.info("Got GPS coordinates, sending to PADA.")
                sm.state = States.ARMING_PADA

            # Blocking until PADA is armed
            elif self.state == States.ARMING_PADA:
                self.logger.info("Waiting for PADA to finish arming.")
                self.arm_pada(target_lat, target_long)
                sm.state = States.READY

            elif self.state == States.READY:
                print("below state check")
                logging.info("Dropping payload.")
                if self.servos is not None:
                    self.servos.drop()
                    print("RAH")
                sm.state = States.DROPPED

            elif self.state == States.DROPPED:
                self.logger.info("PADA Dropped, continuing to collect data.")
                sm.state = States.COLLECT

            elif self.state == States.STOP:
                self.camera.dispose()

            # Handle manual override for state
            if command and command.get("type") == "set_state":
                force_state = command.get("state")
                sm.state = sm.states_lookup[force_state]

            # Handle manual override for PADA release
            if command and command.get("type") == "force_drop":
                sm.state = States.READY
                print("parsing message")

    def init_logging(self):
        """Sets up file directory for writing logs and data."""
        now = datetime.now()
        timestamp = now.strftime("%Y_%m_%d_%H.%M.%S")

        logging_folder = (
            Path(__file__).resolve().parent / self.config.logging["directory"].lower()
        )

        self.data_folder = logging_folder / f"{timestamp}"
        log_file = self.data_folder / "log.txt"
        flight_data_file = self.data_folder / "flight_data.txt"

        # Check if the directories exist and if they don't, make them
        if not os.path.exists(self.data_folder):
            os.makedirs(self.data_folder)
        with open(log_file, "x", encoding="utf-8") as f:
            pass
        with open(flight_data_file, "x", encoding="utf-8") as f:
            pass

        # Configure logging
        self.logger = get_logger(
            sys.stdout,
            log_file,
            logging._nameToLevel[self.config.logging["level"].upper()],
        )

        self.logger.info("Logging configured successfully.")

    def init_comms(self):
        """
        Starts all the sockets used to transmit and receive flight data and images
        """
        try:
            self.plane_pub = PlanePub(self.zmq_queue)
            self.plane_sub = PlaneSub()
            self.radio = Radio()
            logging.info("Sucessfully initialized communication nodes.")

        except Exception as e:
            traceback.print_exc()
            self.logger.error(f"Error initializing sockets: {e}")
            raise e

    def read_command(self):
        """
        Tries to read from the subscriber socket,
        unpacks it, and returns the message received
        """
        try:
            message = self.radio.read_data()
            if message:
                self.logger.info(f"Received message from ground: {message}")
            return message

        except Exception as e:
            self.logger.warning(f"Error reading ground message: {e}")
            traceback.print_exc()
            return None

    def arm_pada(self, target_lat, target_long):
        self.pada = Pada()
        self.pada.arm_pada()
        self.logger.info("Arming PADA.")


if __name__ == "__main__":
    plane = Plane()
