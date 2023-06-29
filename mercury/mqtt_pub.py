import paho.mqtt.client as mqtt
import json
import time
import math
import random

tbird_stad = (49.254485, -123.245623)
broker_url = "mqtt.eclipse.org"
client = mqtt.Client()
client.connect("localhost", 1883, 60)
client.loop_start()
atlas_dict = {"longitude": None, "latitude": None, "altitude": None}
angle = 0  # degrees
off_angle = -40 * math.pi / 180
Rx = 0.0005
Ry = 0.0003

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

    atlas_dict["altitude"] = altitude
    atlas_dict["latitude"] = lat
    atlas_dict["longitude"] = long

    atlas_json = json.dumps(atlas_dict, indent=4)
    client.publish("topic/atlas", atlas_json)
    time.sleep(0.2)
