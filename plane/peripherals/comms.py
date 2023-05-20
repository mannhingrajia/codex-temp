import time
import zmq
import numpy as np
from threading import Thread
from zmq.error import Again
from datetime import datetime
from json import JSONEncoder

class PlanePub:
    def __init__(self,
                 server_ip,
                 data_pub_port,
                 use_localhost,
                 log_file,
                 zmq_queue
                ):

        self.log_file = log_file

        # ----- DATA TRANSMISSION SOCKET ---------- #
        server_ip = "127.0.0.1" if use_localhost else server_ip
        context = zmq.Context()

        # Plane publisher socket (send flight data)
        self.data_pub = context.socket(zmq.PUB)
        data_pub_address = f"tcp://{server_ip}:{data_pub_port}"
        self.log(f"Publishing to {data_pub_address}")
        print(f"Plane pub address: {data_pub_address}")
        self.data_pub.connect(data_pub_address)
        self.data_pub.setsockopt(zmq.SNDHWM, 0)
        context.setsockopt(zmq.LINGER, 1)

        # Start new thread to continuously read from zmq queue and and sends to publisher socket
        zmq_publisher = Thread(target=self.send, daemon=True, args=(zmq_queue,))
        zmq_publisher.start()

    def send(self, zmq_queue):
        '''
            Reads from the queues to try and find matching data-image pairs,
            and sends them, async or something i hope
            NOTE: we may want to switch to a system where we always send data if available, and add image when available
        '''
        while True:
            try:
                item = zmq_queue.get(block=False)
            except:
                # self.log(f"Empty zmq queue")
                continue

            # TODO: Log outgoing data
            # print(f"Publishing data of type {item['type']}")
            self.log(f"Publishing data of type {item['type']}")
            self.data_pub.send_json(item)

    def log(self, message, error = False):
        ''' Fancier print '''
        message = f"{datetime.now()} [Plane Comms - {('Publisher]').ljust(11)} {message}"
        # print(message) # print to terminal, can remove if needed
        # write message to log
        with open(self.log_file, "a") as log:
            log.write(message + "\n")

class PlaneSub:
    def __init__(self,
                 server_ip,
                 plane_sub_port,
                 use_localhost,
                 log_file
                 ):

        self.log_file = log_file
        server_ip = "127.0.0.1" if use_localhost else server_ip
        context = zmq.Context()
        self.plane_sub = context.socket(zmq.SUB)
        address = f"tcp://{server_ip}:{plane_sub_port}"
        self.plane_sub.connect(address)  # SAME AS ground_pub!!!
        self.plane_sub.setsockopt(zmq.SUBSCRIBE, b"")  # accept any bytes in this subscriber
        print(f"plane sub using address {address}")
        time.sleep(1)

    def read(self):
        try:
            message = self.plane_sub.recv_json(flags=zmq.NOBLOCK)
            return message
        except Again:
            pass
            #print("Received no return message from PlaneSub")


    def log(self, message, error = False):
        ''' Fancier print '''
        message = f"{datetime.now()} [Plane Comms - {('Subscriber]').ljust(11)} {message}"
        # write message to log
        with open(self.log_file, "a") as log:
            log.write(message + "\n")
        print(message)

class NumpyArrayEncoder(JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return JSONEncoder.default(self, obj)