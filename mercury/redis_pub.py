import json
import time
import math
import random
import redis

from atlas_classes import TargetPrediction, AtlasDataPacket

from dataclasses import asdict

tbird_stad = (49.254485, -123.245623)
# Connect to Redis client
redis_client = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)
atlas_dict = AtlasDataPacket(0, 0, 0, None)
angle = 0  # degrees
off_angle = -40 * math.pi / 180
Rx = 0.0005
Ry = 0.0003

current_time = time.time()
flag = False


def random_hex_colour():
    return f"#{random.randint(0, 255):02x}{random.randint(0, 255):02x}{random.randint(0, 255):02x}"


while True:
    # 1. Get the lat long of the flight path
    angle += 2
    angle %= 360
    rad = angle * math.pi / 180
    lat = (
        tbird_stad[0]
        + Rx * math.cos(rad) * math.cos(off_angle)
        - Ry * math.sin(rad) * math.sin(off_angle)
    )
    long = (
        tbird_stad[1]
        + Rx * math.cos(rad) * math.sin(off_angle)
        + Ry * math.sin(rad) * math.cos(off_angle)
    )

    # 2. Get the altitude
    altitude = 15 + random.uniform(-0.5, 0.5)

    # atlas_dict["altitude"] = altitude
    # atlas_dict["latitude"] = lat
    # atlas_dict["longitude"] = long

    atlas_packet = AtlasDataPacket(lat, long, altitude, "pain")

    atlas_dict = asdict(atlas_packet)

    prediction = TargetPrediction(0, 0, "#000000", False)
    if angle in range(250, 310, 10) and random.random() < 0.4:
        prediction = TargetPrediction(
            lat + random.uniform(-0.00005, 0.00005),
            long + random.uniform(-0.00005, 0.00005),
            random_hex_colour(),
            bool(random.getrandbits(1)),
        )
        prediction_dict = asdict(prediction)
        prediction_json = json.dumps(prediction_dict, indent=4)
        redis_client.publish("target_prediction", prediction_json)
        # print(prediction_dict)

    # print(atlas_dict)

    atlas_json = json.dumps(atlas_dict, indent=4)
    redis_client.publish("atlas", atlas_json)

    state = {"state": "dropped"}

    # publish a message after 30 seconds to indicate that the target has been dropped
    if not flag and time.time() - current_time > 30:
        state_json = json.dumps(state, indent=4)
        redis_client.publish("state", state_json)
        flag = True
        print("state published")

    time.sleep(0.2)
