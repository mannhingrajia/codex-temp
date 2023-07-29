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
import sys
import json
import yaml
import traceback
import imutils
from copy import copy
from datetime import datetime
from queue import Queue
from time import sleep
from utilities.states import States, StateMachine
from utilities.helpers import *
from peripherals.comms import PlanePub, PlaneSub
from peripherals.sensors import Sensors
from peripherals.servos import Servos
from peripherals.sprite import Pada
from peripherals.camera import Camera
from dotenv import load_dotenv

load_dotenv()

use_server = os.environ["use_server"].lower() == "true"


# use config["stuff"] to configure things in the code
plane_py_dir = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(plane_py_dir, "config.yaml")
with open(config_path, "r") as yml_file:
    try:
        config = yaml.safe_load(yml_file)
        start_mode = config["start_mode"]
        peripherals_config = config["peripherals"]
        comms_config = config["communication"]
        logging_config = config["logging"]
        devel_config = config["development"]
        devel_config["use_localhost"] = not use_server
        imu_data_format = config["imu_data_structure"]
        gps_data_format = config["gps_data_structure"]
        img_data_format = config["img_data_structure"]
        state_data_format = config["state_data_structure"]
    except yaml.YAMLError as exc:
        print(exc)


class Plane:
    def __init__(self):
        self.count = 0  # used for images
        self.state = (
            States.COLLECT
            if start_mode.lower() == "collect"
            else States.PREFLIGHT
            if start_mode.lower() == "preflight"
            else States.IDLE
        )

        self.zmq_queue = Queue()  # Thread-safe queue for zmq publishing

        # Init camera and sensors
        self.init_log_files()
        self.camera = Camera(peripherals_config, devel_config, img_data_format, self.data_directory, self.count, self.zmq_queue)
        self.init_communications()

        # Initialize sensors and read constantly
        self.sensors = Sensors(peripherals_config["sensor_port"])
        self.servos = Servos() if is_raspberrypi() else None  # @TODO rewrite servo and

        if self.sensors.fake:
            self.log("Using randomly generated data, is the Pixhawk connected?")
        if not self.servos:
            self.log("Couldn't connect to GPIO, is this running on a Pi?")

        # Run state machine
        try:
            self.fly()
        except Exception as e:
            self.log(e)
            self.log("Caught exception, exiting")
            traceback.print_exc()
            self.camera.dispose_camera
            '''self.cap.release()
            cv2.destroyAllWindows()
            sys.exit(1)'''

    def preflight_checks(self):
        """Calibrate altitude and perform other checks before starting sensor threads"""
        self.log("Calibrating altitude")
        self.sensors.calibrate_altitude(samples=20)
        self.sensors.read_data(
            imu_format=imu_data_format,
            gps_format=gps_data_format,
            zmq_queue=self.zmq_queue,
        )
        self.log("Sensor threads started")

    def fly(self):
        # Start state machine
        sm = StateMachine(self.state)
        self.log("Starting State Machine")

        target_lat = None
        target_long = None

        # Working loop
        while sm.state != States.STOP:
            # Removed time buffer, needs testing!!

            # Set self.state to sm.state
            if self.state != sm.state:
                # Push plane state data packet to zmq queue
                self.log("State changed to " + str(sm.state)[7:])
                state_data = copy(state_data_format)
                state_data["state"] = str(sm.state)[
                    7:
                ]  # Need to convert to string or else ZMQ can't serialize the data
                state_data["timestamp"] = time.time_ns() // 1000000
                self.zmq_queue.put(state_data)

            self.state = sm.state

            # Read ZMQ socket for new commands from ground
            command = self.read_command()

            # Check plane states
            if self.state == States.PREFLIGHT:
                """Run preflight checks and then go to idle mode"""
                self.preflight_checks()
                sm.state = States.IDLE

            elif self.state == States.IDLE:
                ''' Just send sensor data, just wait for ground to send start command'''
                if command and command.get("type") == 'capture':
                    self.camera.read_image()

            elif self.state == States.COLLECT:
                ''' Send image + sensor Tdata '''
                self.camera.read_image()
                if command and command.get("type") == "set_target":
                    # Target validation, only change state if target != None
                    if command.get("latitude") and command.get("longitude"):
                        target_lat = command.get("latitude")
                        target_long = command.get("longitude")
                        sm.state = States.GPS_AVAIL

            elif self.state == States.GPS_AVAIL:
                """Get GPS coordinates from command and arm PADA"""
                self.log("Got GPS coordinates, sending to PADA")
                sm.state = States.ARMING_PADA

            # Blocking until PADA is armed
            elif self.state == States.ARMING_PADA:
                self.log("Waiting for PADA to finish arming")
                self.arm_pada(target_lat, target_long)
                sm.state = States.READY

            elif self.state == States.READY:
                self.log("Dropping payload")
                if self.servos:
                    self.servos.drop()
                sm.state = States.DROPPED

            elif self.state == States.DROPPED:
                # self.log("Mission complete, coming home")
                HI = 5

            elif self.state == States.STOP:
                # ARY: always repeat yourself
                self.log("State changed to " + str(sm.state)[7:])
                state_data = copy(state_data_format)
                state_data["state"] = str(sm.state)[
                    7:
                ]  # Need to convert to string or else ZMQ can't serialize the data
                state_data["timestamp"] = time.time_ns() // 1000000
                self.zmq_queue.put(state_data)
                sleep(0.05) # Allow state_data to send to ground
                self.camera.dispose_camera
                '''self.cap.release()
                cv2.destroyAllWindows()
                sys.exit(0)'''

            # Handle manual override for state
            if command and command.get("type") == "set_state":
                force_state = command.get("state")
                sm.state = sm.states_lookup[force_state]

            # Handle manual override for PADA release
            if command and command.get("type") == "force_drop":
                sm.state = States.READY

    def init_log_files(self):
        """Sets up file directory for writing logs and data."""
        now = datetime.now()

        # check if the directories exist and if they don't, make them
        if not os.path.isdir(logging_config["data_directory"]):
            os.makedirs(logging_config["data_directory"])

        self.data_directory = now.strftime(
            f"{logging_config['data_directory']}/%Y_%m_%d_%H.%M.%S"
        )
        os.makedirs(self.data_directory)
        self.data_file = f"{self.data_directory}/!data.csv"
        self.log_file = now.strftime(f"{self.data_directory}/!log.txt")

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write("Plane Config:\n")
            f.write(json.dumps(config, sort_keys=True, indent=2))
            f.write("\n\nLogs:\n")

        # with open(self.data_file, "a", encoding="utf-8") as f:
        #     f.write(str(now) + "\n")
        #     f.write(str(list(data_format.keys())).strip("[]") + "\n")

        self.log(f"Outputting flight log to {self.data_directory}")

    '''def init_camera(self):
        """ Sets up opencv video output by checking the config """
        if peripherals_config["use_camera"]:
            video_source = peripherals_config["camera_source"]
        else:
            plane_py_dir = os.path.dirname(os.path.abspath(__file__))
            video_source = os.path.join(plane_py_dir, peripherals_config["video_file"])
        self.cap = cv2.VideoCapture(video_source)
    '''

    def init_communications(self):
        """
        Starts all the sockets used to transmit and receive flight data and images
        """
        try:
            self.plane_pub = PlanePub(
                comms_config["server_ip"],
                comms_config["plane_pub_port"],
                devel_config["use_localhost"],
                self.log_file,
                self.zmq_queue,
            )

            self.plane_sub = PlaneSub(
                comms_config["server_ip"],
                comms_config["plane_sub_port"],
                devel_config["use_localhost"],
                self.log_file,
            )

            self.log("Sucessfully initialized communication nodes")

        except Exception as e:
            traceback.print_exc()
            self.log(f"Error initializing sockets: {e}")

    def read_command(self):
        """
        Tries to read from the subscriber socket,
        unpacks it, and returns the message received

         Message format(s):
            1. Take a single picture with camera
            {
                "type"      : "capture"
            }

            2. Set state of plane to ______
            {
                "type"      : "set_state"
                "state"     : (STOP, PREFLIGHT, IDLE, COLLECT)
            }

            3. Send target (+drop PADA when armed)
            {
                "type"      : "set_target"
                "latitude"  : longitude in degrees
                "longitude" : latitude in degrees
            }
        """
        try:
            message = self.plane_sub.read()
            if message:
                print(f"Received message from ground: {message}")
            return message

        except Exception as e:
            self.log(f"Error reading ground message: {e}", error=True)
            traceback.print_exc()
            return None

    '''def read_image(self):
        """ Reads the video source and tries to save it to file as well """

        ret, frame = self.cap.read()

        # Loop video if not a webcam
        if not ret and not peripherals_config["use_camera"]:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()

        # Save data if we were using an actual camera
        elif ret and peripherals_config["use_camera"]:
            save_ret = cv2.imwrite(f"{self.data_directory}/{self.count}.jpg", frame)
            if save_ret:
                self.count += 1
            else:
                self.log("Error saving image to disk")
        elif ret and not peripherals_config["use_camera"]:
            self.log("Sent fake image")
        else:
            self.log(
                "Error reading physical camera: Check the config or wiring", error=True
            )

        if devel_config["show_images"]:
            display = cv2.resize(frame, dsize=tuple(peripherals_config["display_size"]))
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
        img_data = copy(img_data_format)
        img_data["image"] = jpg_buffer.tolist()
        img_data["timestamp"] = time.time_ns() // 1000000
        self.zmq_queue.put(img_data)
    '''
    def arm_pada(self, target_lat, target_long):
        self.pada = Pada()
        self.pada.arm_pada()
        self.log("Arming PADA")

    def set_drop_location(self, data: dict = None):
        self.log("wrote new file")
        with open("drop_location.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def log(self, message, error=False):
        """Fancier print"""
        message = (
            f"{datetime.now()} [Kyogre - {(self.state.name + ']').ljust(11)} {message}"
        )

        if devel_config["debug"] and not error:
            print(message)

        if devel_config["errors"] and error:
            print(message)

        with open(self.log_file, "a") as log:
            log.write(message + "\n")


if __name__ == "__main__":
    plane = Plane()
