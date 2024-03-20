import redis
import time
import json
import os

from ubcaerodesign.networking import make_zmq_socket
from ubcaerodesign.logging_helper import get_logger


def read_images(local, ground_sub_port):
    logger = get_logger()
    img_count = 0

    redis_host = os.environ.get("redis_host", "127.0.0.1")
    redis_inst = redis.Redis(host=redis_host, port=6379, decode_responses=True)

    server_ip = "0.0.0.0" if local else "144.126.213.3"
    connect_or_bind = "bind" if local else "connect"
    ground_sub = make_zmq_socket(
        server_ip, ground_sub_port, "image_reader", connect_or_bind, "sub"
    )

    while True:
        # Optional sleep to control the rate of data generation and sending
        time.sleep(0.1)  # Adjust this to control the rate of data generation

        try:
            data = ground_sub.recv_json()
        except Exception as e:
            logger.warning(f"Ignoring Bad JSON: {e}")
            continue

        # check type for img, imu, or gps
        data_type = data.get("type")

        if data_type == "img":
            # if it's an img packet, use redis to pubsub it to ggui
            if img_count % 100 == 0:
                logger.info(f"Received image {img_count}")
            img_count += 1
            redis_inst.publish(
                "image",
                json.dumps({"image": data.get("image"), "time": data.get("timestamp")}),
            )
