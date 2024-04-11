import redis
import time
import json
import os
from ubcaerodesign.networking import make_zmq_socket
from ubcaerodesign.logging_helper import get_logger


def read_images(local, ground_sub_port):
    logger = get_logger()
    img_count = 0

    redis_inst = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)

    # set up ZMQ socket
    server_ip = "0.0.0.0" if local else "144.126.213.3"
    connect_or_bind = "bind" if local else "connect"
    ground_sub = make_zmq_socket(
        server_ip, ground_sub_port, "image_reader", connect_or_bind, "sub"
    )

    while True:
        time.sleep(0.1)  # adjust to manage the incoming data rate

        try:
            # receive data from ZMQ socket
            data = ground_sub.recv_json()
            data_type = data.get("type")

            if data_type == "img":
                img_count += 1
                if img_count % 100 == 0:
                    logger.info(f"Received image {img_count}")

                # queue image data into Redis
                redis_inst.lpush(
                    "image_queue",
                    json.dumps(
                        {"image": data.get("image"), "time": data.get("timestamp")}
                    ),
                )

        except Exception as e:
            logger.warning(f"Ignoring bad JSON or error: {e}")
