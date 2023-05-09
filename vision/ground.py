# ground half of zero message queue bridge
# This server listens to a publisher (client), but if it is slower than the client
# e.g. because it is processing images, it'll build up a queue, so I am using
# the multithreading advice from here: https://github.com/jeffbass/imagezmq/blob/master/docs/fast-pub-sub.
# However, it seems to be bottle-necked when actually testing with the Rasp Pi so idk
# This repo's ground.py is here for testing rapidly with client/localtest. When it is actually used, it is integrated
# into Dash's server.py, with most of it copied and pasted.
import zmq
import imagezmq
import cv2
import bson
import threading
from threading import Thread
import socket
import numpy as np

use_rasp_pi_ip = False

class Server(Thread):

    def __init__(self):
        Thread.__init__(self)
        self.running = True

        if use_rasp_pi_ip:
            self.ip = "*"

            # when connecting to pi
            self.planeip = "192.168.4.1"
            
        else:
            self.ip = socket.gethostbyname(socket.gethostname())
            self.planeip = self.ip
            
        self.data_sub_port = 5555  # commonly unused port
        self.im_sub_port = 5550

    def stop(self):
        self.running = False

    def start(self):

        # example data
        ground_data = {"latitude": 0, "longitude": 0, "time": 0, "command": False}

        bson_ground_data = bson.dumps(ground_data)

        context = zmq.Context()
        receiver = VideoStreamSubscriber(self.ip, self.im_sub_port)

        # ground publisher, publishing PADA Drop
        ground_pub = context.socket(zmq.PUB)
        ground_pub.bind(f"tcp://{self.ip}:5554")
        context.setsockopt(zmq.LINGER, 1)

        # ground subscriber, subscribing to flight data
        ground_sub = context.socket(zmq.SUB)
        ground_sub.connect(f"tcp://{self.planeip}:5555")
        ground_sub.setsockopt(zmq.SUBSCRIBE, b"")


        print("[Server] - Server ready and waiting for client to connect")
        while True:

            # Receive data
            _, image = receiver.receive()
            frame = cv2.imdecode(np.frombuffer(image, dtype="uint8"), -1)
            cv2.imshow('received image', frame)
            h, w, _ = frame.shape

            message = ground_sub.recv()
            data = bson.loads(message)

            # Tell the client we got everything
            print("[Server] - Received data point {}".format(data["id"]))

            # Send GPS data and drop command
            ground_pub.send(bson_ground_data)
            print("[Server] - Sent data and command")

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        print("Trying to destroy server window")
        cv2.destroyAllWindows()
        cv2.waitKey(1)
        exit(0)


class VideoStreamSubscriber:
    """Helper class that makes ZMQ Images bypass queue and always reveal the latest image."""
    def __init__(self, hostname, port):
        self.hostname = hostname
        self.port = port
        self._stop = False
        self._data_ready = threading.Event()
        self._thread = threading.Thread(target=self._run, args=())
        self._thread.daemon = True
        self._thread.start()

    def receive(self, timeout=12000.0):
        flag = self._data_ready.wait(timeout=timeout)
        if not flag:
            raise TimeoutError(
                "Timeout while reading from subscriber tcp://{}:{}".format(
                    self.hostname, self.port
                )
            )
        self._data_ready.clear()
        return self._data

    def _run(self):
        receiver = imagezmq.ImageHub(
            "tcp://{}:{}".format(self.hostname, self.port), REQ_REP=False
        )
        while not self._stop:
            self._data = receiver.recv_jpg()
            self._data_ready.set()
        receiver.close()

    def close(self):
        self._stop = True


if __name__ == "__main__":
    server = Server()
    server.start()
