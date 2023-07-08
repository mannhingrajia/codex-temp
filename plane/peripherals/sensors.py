from __future__ import print_function
from pymavlink import mavutil
from datetime import datetime
from copy import copy
from threading import Thread
from threading import current_thread
from threading import get_ident
from threading import get_native_id
import random
import time
from time import sleep
import zmq

# from ..utilities.helpers import millis


class Sensors:
    def __init__(self, port, baud=57600, tries=30, fake=False):
        self.port = port  # Can check which serial port by using 'lsusb'
        self.fake = fake
        self.baud = baud
        self.tries = tries

        # For more pymavlink functions: https://mavlink.io/en/mavgen_python/
        try:
            self.mav_connection = mavutil.mavlink_connection(self.port, self.baud)
            self.mav_connection.wait_heartbeat()
            self.mav_connection.mav.request_data_stream_send(
                self.mav_connection.target_system,
                self.mav_connection.target_component,
                mavutil.mavlink.MAV_DATA_STREAM_ALL,
                15,
                1,
            )
            print(f"{datetime.now()} [Pixhawk] - Connection successful")
            self.generator = None

        except Exception as e:
            print(f"{datetime.now()} [Pixhawk] - Connection failed, using fake data")
            self.fake = True
            import fake_data.fake_lat_long_generator as fake_lat_long_generator

            self.generator = fake_lat_long_generator.fake_oval_gps_generator()

    def calibrate_altitude(self, samples=20):
        count, sum = 0.0, 0.0
        if self.fake:
            while count < samples:
                alt = next(self.generator)[2]  # gets generated altitude value in feet
                sum += alt
                count += 1
        else:
            while count < samples:
                gps_data = self.mav_connection.recv_match(
                    type="GLOBAL_POSITION_INT", blocking=True
                )
                sum += gps_data.alt / 304.8  # convert to feet
                count += 1

        self.altitude_offset = sum / count  # altitude offset in ft

    def read_data(self, zmq_queue, imu_format={}, gps_format={}):
        """Start threads to read mavlink sensor data and write to zmq queue"""
        # Complete list of mavlink messages: https://mavlink.io/en/messages/common.html
        gps_thread = Thread(
            target=self.read_gps, daemon=True, args=(zmq_queue, gps_format)
        )
        gps_thread.start()
        # imu_thread = Thread(target=self.read_imu, daemon=True, args=(zmq_queue, imu_format))
        # imu_thread.start()

    def read_imu(self, zmq_queue, imu_format):
        while True:
            imu_data = copy(imu_format)

            if self.fake:
                for key in imu_data.keys():
                    if key != "timestamp" and key != "type":
                        imu_data[key] = round(random.uniform(-15, 15), 4)
            else:
                # Get real data from pixhawk
                imu = self.mav_connection.recv_match(type="RAW_IMU", blocking=True)
                imu_data["ax"] = imu.xacc
                imu_data["ay"] = imu.yacc
                imu_data["az"] = imu.zacc
                imu_data["gx"] = imu.xgyro
                imu_data["gy"] = imu.ygyro
                imu_data["gz"] = imu.zgyro
                imu_data["mx"] = imu.xmag
                imu_data["my"] = imu.ymag
                imu_data["mz"] = imu.zmag

            # Add timestamp and push imu packet to zmq queue
            imu_data["timestamp"] = time.time_ns() // 1000000
            print(imu_data)
            zmq_queue.put(imu_data)

            if self.fake:
                sleep(0.03333)  # To achieve 30Hz data rate

    def read_gps(self, zmq_queue, gps_format):
        gps_count = 0
        while True:
            gps_data = copy(gps_format)
            if gps_count % 20 == 0:
                print(f"Read GPS data {gps_count}")
            if self.fake:
                lat, long, alt = next(self.generator)
                gps_data["bearing"] = round(random.uniform(-15, 15), 4)
                gps_data["latitude"] = lat
                gps_data["longitude"] = long
                gps_data["altitude"] = alt - self.altitude_offset
            else:
                # Get real data from pixhawk
                gps = self.mav_connection.recv_match(
                    type="GLOBAL_POSITION_INT", blocking=True
                )
                gps_data["altitude"] = (
                    gps.alt / 304.8
                ) - self.altitude_offset  # in feet
                gps_data["latitude"] = gps.lat
                gps_data["longitude"] = gps.lon
                gps_data["bearing"] = gps.hdg / 100.0

            gps_count += 1
            # Add timestamp and push gps packet to zmq queue
            gps_data["timestamp"] = time.time_ns() // 1000000
            # print(gps_data)
            zmq_queue.put(gps_data)

            if self.fake:
                sleep(0.125)  # To achieve 8Hz data rate
