"""
Goal: we want to test the system without flight data coming from the plane, but with ground truth data (not fake)
- The system normally reads flight data from the serial port.
- There is no cross-platform solution to simulate data coming from a virtual serial port
- instead, we just put flight data directly in redis and publish it to Icarus from this script.
- pictures are published to the server and then read by the gamer gui process.
- this file specifically reads the gps metadata from the drone pictures flying over the UBC field.
"""


import datetime
from pathlib import Path
from copy import copy
import time
import json

import redis
import piexif
import imutils
import cv2
from ubcaerodesign.networking import make_zmq_socket


def extract_metadata(file_path):
    """Read gps, altitude, timestamp data from ground truth drone images"""
    # Extract EXIF data using piexif
    exif_dict = piexif.load(file_path)
    # Extract the GPS information
    if piexif.GPSIFD.GPSLatitude in exif_dict["GPS"]:
        lat = convert_to_decimal(exif_dict["GPS"][piexif.GPSIFD.GPSLatitude])
        long = -1 * convert_to_decimal(exif_dict["GPS"][piexif.GPSIFD.GPSLongitude])
    else:
        lat, long = (
            -1,
            -1,
        )

    # Extract the altitude information
    if piexif.GPSIFD.GPSAltitude in exif_dict["GPS"]:
        altitude_numerator, altitude_denominator = exif_dict["GPS"][
            piexif.GPSIFD.GPSAltitude
        ]
        alt = altitude_numerator / altitude_denominator
    else:
        alt = -1

    # could also get timestamp, but then redis will be unhappy with old timestamps mixing with new
    return dict(lat=lat, long=long, alt=alt)


def convert_to_decimal(gps_tuple):
    """Convert gps from degrees minutes seconds to decimal."""
    degrees_numerator, degrees_denominator = gps_tuple[0]
    degrees = degrees_numerator / degrees_denominator
    minutes_numerator, minutes_denominator = gps_tuple[1]
    minutes = minutes_numerator / minutes_denominator
    seconds_numerator, seconds_denominator = gps_tuple[2]
    seconds = seconds_numerator / seconds_denominator

    return degrees + (minutes / 60.0) + (seconds / 3600.0)


def publish_images_and_flight_data(
    use_remote_server, ground_pub_port=5555, delay_s=0.1
):
    """
    Publishing ground truth images to the server, gps data to redis, and altitude to icarus to test system.
    We could try sending at the same rate as the images were taken but that's not necessary, just publish every
    delay_s seconds
    """
    redis_inst = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)
    server_ip = "144.126.213.3" if use_remote_server else "127.0.0.1"
    image_pub = make_zmq_socket(server_ip, ground_pub_port, "plane", "connect", "pub")
    icarus_publisher = make_zmq_socket(
        "127.0.0.1", 6000, "serial_radio", "connect", "pub"
    )

    ground_truth_path = Path(__file__).parent / "data" / "ground_truth_dataset"
    all_images = list(ground_truth_path.glob("*.JPG"))
    num_images = len(all_images)
    image_index = 0
    # sort numerically, so pictures are coherent
    all_images.sort(key=lambda x: int(x.stem.split("_")[1]))

    # track state of pada drop so we can lock the altitude
    pada_dropped = False
    pada_altitude_locked = None

    while True:
        # similar to code in serial_radio.py, but just for tracking pada_dropped status when running in fake mode
        while (serial_send := redis_inst.rpop("serial_send_queue")) is not None:
            # serial send is a json string, decode to check if it's a pada drop
            print(f"Interpreting serial data: {serial_send}")
            try:
                data = json.loads(serial_send)
            except (
                json.decoder.JSONDecodeError
            ):  # if for some reason it's invalid, don't crash this process
                print(f"Bad data in send queue (JSON Decode): {serial_send}")
                continue

            # if we send any pada-dropping commands, set pada_dropped to true
            if data.get("type") in ["set_target", "force_drop"]:
                pada_dropped = True

        image_path = all_images[image_index % num_images]  # loop through images forever
        metadata = extract_metadata(str(image_path))

        # send image with timestamp to server
        frame = cv2.imread(str(image_path))
        frame = imutils.resize(frame, width=384)
        ret, jpg_buffer = cv2.imencode(
            ".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80]
        )
        timestamp = time.time_ns() // 1000000
        img_data = {"type": "img", "image": jpg_buffer.tolist(), "timestamp": timestamp}
        image_pub.send_json(img_data)

        # add gps data to redis
        gps_data_dict = {
            "alt": metadata["alt"],
            "lat": metadata["lat"],
            "long": metadata["long"],
        }
        redis_inst.xadd("gps", gps_data_dict, id=str(timestamp))

        # send altitude to icarus
        altitude = metadata["alt"]
        if pada_dropped and pada_altitude_locked is None:
            # the first time we know pada_dropped is true, lock the altitude
            pada_altitude_locked = altitude
        pada_altitude = pada_altitude_locked if pada_dropped else altitude
        icarus_data = {
            "aircraft_alt": altitude,
            "pada_alt": pada_altitude,
            "pada_dropped": pada_dropped,
            "time": int(time.time() * 1000),
        }
        icarus_publisher.send_json(icarus_data)

        image_index += 1
        time.sleep(delay_s)
