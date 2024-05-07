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
from threading import Thread, Event
from collections import deque

from ubcaerodesign.networking import get_logger


class Plane:
    def __init__(self, radio_only=False):
        # Init config
        self.config = Config()
        self.radio_only = radio_only
        # Init plane state
        self.state = (
            States.COLLECT
            if self.config.plane["start_state"].lower() == "collect"
            else States.IDLE
        )

        self.times_dropped = 0

        # Init zmq publishing queue
        self.zmq_queue = deque(maxlen=50)
        self.sensor_queue = Queue()

        # Init logging and comms and makes data logging folder
        self.init_logging()
        self.init_comms()

        # Init sensors, sensor fusion, servos, and camera
        self.logger.info("Starting sensors")
        self.sensors = Sensors(self.sensor_queue, self.data_folder)
        sensors_thread = Thread(target=self.sensors.read_in_thread, daemon=True)
        sensors_thread.start()
        self.logger.info("Starting camera")
        self.camera_thread = None

        if not self.radio_only:
            self.camera = Camera(self.data_folder, self.zmq_queue)
            self.camera_stop_event = Event()
        self.logger.info("Starting servos")
        self.servos = Servos() if is_raspberrypi() else None
        if self.servos is not None:
            self.servos.reset()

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

    def fly(self):
        logging.info("Emptying serial radio queue")
        while self.read_command() is not None:
            continue
        logging.info("Starting fly while loop.")

        collect_images = False
        force_drop_count = 0
        stop_drop_count = 0
        loop_counter = 0

        while True:
            # Read ZMQ socket for new commands from ground
            command = self.read_command()

            if command is not None:
                command = command.lower()
                logging.info(f"Received command: {command}")
                if "stop" in command:
                    stop_drop_count += 1
                    if stop_drop_count % 2 == 0:
                        sys.exit(0)

                elif "force" in command:
                    if self.servos is not None:
                        force_drop_count += 1
                        if force_drop_count % 3 == 0:
                            self.servos.go_crazy()
                        else:
                            self.servos.drop()

                elif "collect" in command:
                    collect_images = True

                elif "idle" in command:
                    collect_images = False

            if collect_images and not self.radio_only:
                if self.camera_thread is None or not self.camera_thread.is_alive():
                    self.camera_thread = Thread(
                        target=self.camera.read_image_into_queue_async,
                        daemon=True,
                        args=(self.camera_stop_event,),
                    )
                    self.camera_thread.start()
            elif self.camera_thread is not None and self.camera_thread.is_alive():
                self.camera_stop_event.set()
                self.camera_thread.join()
                self.camera_thread = None

            while not self.sensor_queue.empty():
                flight_data = self.sensor_queue.get()
                self.radio.send_data(flight_data)

            loop_counter += 1
            if loop_counter % 10000 == 0:
                self.logger.info(f"Loop count: {loop_counter}")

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
            self.logger.info("Starting plane_pub")
            if not self.radio_only:
                self.plane_pub = PlanePub(self.zmq_queue)
            # self.logger.info("Starting plane_sub")
            # self.plane_sub = PlaneSub()
            self.logger.info("Starting Radio")
            self.radio = Radio()
            self.logger.info("Successfully initialized communication nodes.")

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
    if len(sys.argv) > 1:
        plane = Plane(radio_only=True)
    else:
        plane = Plane()
