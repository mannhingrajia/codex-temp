import time
import zmq
import numpy as np
import logging
from threading import Thread
from zmq.error import Again
from datetime import datetime
from json import JSONEncoder
from utilities.config import Config


class PlanePub:
    def __init__(self, zmq_queue):
        # ----- DATA TRANSMISSION SOCKET ---------- #
        self.config = Config()
        server_ip = (
            "127.0.0.1"
            if not self.config.use_server
            else self.config.plane["remote_server"]
        )
        context = zmq.Context()

        # Plane publisher socket (send flight data)
        self.data_pub = context.socket(zmq.PUB)
        data_pub_address = f"tcp://{server_ip}:{self.config.plane['pub_port']}"
        logging.info(f"Plane pub address: {data_pub_address}")
        self.data_pub.connect(data_pub_address)
        self.data_pub.setsockopt(zmq.SNDHWM, 0)
        context.setsockopt(zmq.LINGER, 1)

        # Start new thread to continuously read from zmq queue and and sends to publisher socket
        zmq_publisher = Thread(target=self.send, daemon=True, args=(zmq_queue,))
        zmq_publisher.start()

    def send(self, zmq_queue):
        """
        Reads from the queues to try and find matching data-image pairs,
        and sends them, async or something i hope
        NOTE: we may want to switch to a system where we always send data if available, and add image when available
        """
        while True:
            try:
                item = zmq_queue.get(block=False)
            except:
                continue

            logging.debug(f"Publishing data of type {item['type']}")
            self.data_pub.send_json(item)


class PlaneSub:
    def __init__(self):
        self.config = Config()

        server_ip = (
            "127.0.0.1"
            if not self.config.use_server
            else self.config.plane["remote_server"]
        )
        context = zmq.Context()
        self.plane_sub = context.socket(zmq.SUB)
        address = f"tcp://{server_ip}:{self.config.plane['sub_port']}"
        self.plane_sub.connect(address)
        self.plane_sub.setsockopt(
            zmq.SUBSCRIBE, b""
        )  # accept any bytes in this subscriber

        logging.info(f"Plane sub address {address}.")
        time.sleep(1)

    def read(self):
        try:
            message = self.plane_sub.recv_json(flags=zmq.NOBLOCK)
            return message
        except Again:
            pass
