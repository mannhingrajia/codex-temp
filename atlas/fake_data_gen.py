import math
from atlas_classes import TargetPrediction, AtlasDataPacket
import random


tbird_stad = (49.254485, -123.245623)
thunderbirds_rc = (32.61029, -97.48494)


def fake_oval_gps_generator(center=tbird_stad):
    # Fake generator that produces AtlasDataPackets, which has lat, long, altitude, and possibly a prediction
    # generator that creates gps points in an oval around tbird stadium with an angle of -40 from the x axis
    # math is from https://math.stackexchange.com/a/2647450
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
            center[0]
            + Rx * math.cos(rad) * math.cos(off_angle)
            - Ry * math.sin(rad) * math.sin(off_angle)
        )
        long = (
            center[1]
            + Rx * math.cos(rad) * math.sin(off_angle)
            + Ry * math.sin(rad) * math.cos(off_angle)
        )

        # 2. Get the altitude
        altitude = 15 + random.uniform(-0.5, 0.5)

        # 3. simulate detecting targets along one long arm of the oval
        prediction = None
        if angle in range(250, 310, 10) and random.random() < 0.4:
            prediction = TargetPrediction(
                lat + random.uniform(-0.00005, 0.00005),
                long + random.uniform(-0.00005, 0.00005),
                random_hex_colour(),
                bool(random.getrandbits(1)),
            )

        yield AtlasDataPacket(lat, long, altitude)


def random_hex_colour():
    return f"#{random.randint(0, 255):02x}{random.randint(0, 255):02x}{random.randint(0, 255):02x}"
