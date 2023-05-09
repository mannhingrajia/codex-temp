"""Server, mostly copied from Telemetry repo but with modifications."""
import zmq
import imagezmq
import bson
import threading
from threading import Thread
import sys


default_ground_data = {"latitude": 0, "longitude": 0, "altitude": 0, "command": False}


class Server(Thread):
    """Server class, copied over from Telemetry repo."""

    def __init__(self, config):
        """Init."""
        Thread.__init__(self)
        print("Using cellular-based server")
        self.running = True
        self.plane_send = False
        if config["cellular"] == "real":
            server_ip = config["server_ip"]
        elif config["cellular"] == "fake":
            server_ip = "localhost"
        else:
            raise Exception("Invalid config.yaml field: cellular")
        ground_pub_port, ground_sub_port = (
            config["ground_pub_port"],
            config["ground_sub_port"],
        )
        self.pub_address = f"tcp://{server_ip}:{ground_pub_port}"
        self.sub_address = f"tcp://{server_ip}:{ground_sub_port}"
        print(f"Publishing to {self.pub_address}")
        print(f"Subscribing to {self.sub_address}")
        self.ground_data = default_ground_data

    def stop(self):
        """Kill server.

        Unused.
        """
        self.running = False

    def set_drop(self, latitude, longitude, altitude):
        """
        Set PADA Target Location Data.

        Primes it to be sent by setting plane_send to true
        :param latitude: latitude of target location
        :param longitude: longitude of target location
        :return: None
        """
        self.ground_data = {
            "latitude": latitude,
            "longitude": longitude,
            "altitude": altitude,
            "command": "PADA",
        }
        self.plane_send = True

    def trigger_drop(self):
        self.ground_data = {
            "command": "DROP",
        }
        self.plane_send = True

    def ping_servo(self):
        self.ground_data = {"command": "SERVO"}
        self.plane_send = True

    def trigger_reset(self):
        self.ground_data = {"command": "RESET"}
        self.plane_send = True

    def start(self):
        """Turn on server."""
        context = zmq.Context()
        # anything that receives stuff should connect() to pi_ip, anything that sends stuff should bind()s to ip
        # receiver = VideoStreamSubscriber(self.pi_ip, self.im_sub_port)
        # ground publisher, publishing PADA Drop
        ground_pub = context.socket(zmq.PUB)
        ground_pub.connect(self.pub_address)
        context.setsockopt(zmq.LINGER, 1)
        # ground subscriber, subscribing to flight data
        ground_sub = context.socket(zmq.SUB)
        ground_sub.connect(self.sub_address)
        ground_sub.setsockopt(zmq.SUBSCRIBE, b"")

        print("[Server] - Server ready and waiting for client to connect")
        while True:
            try:
                # Receive data
                # _, image = receiver.receive()
                # frame = cv2.imdecode(np.frombuffer(image, dtype="uint8"), -1)
                # h, w, _ = frame.shape

                message = ground_sub.recv()
                try:
                    data = bson.loads(message)
                except Exception as e:
                    print("Possibly zero length message")
                    continue

                # Tell the client we got everything
                if data["id"] < 10 or data["id"] % 10 == 0:
                    sys.stdout.write("\r")
                    sys.stdout.write(
                        "[Server] - Received data point {}".format(data["id"])
                    )
                    sys.stdout.flush()

                # Send GPS data and drop command
                if self.plane_send:
                    bson_ground_data = bson.dumps(self.ground_data)
                    ground_pub.send(bson_ground_data)
                    print(f"[Server] - Sent dict to plane: {self.ground_data}")
                    self.plane_send = False
                    self.ground_data = default_ground_data

                if message:
                    yield data
                else:
                    yield None, None

            except Exception as e:
                # if the script stops running, close the socket gracefully
                print(f"Exception found {e}")
                print("Killing ZMQ context")
                context.destroy()
                raise e


class VideoStreamSubscriber:
    """Helper class that makes ZMQ Images bypass queue and always reveal the latest image."""

    def __init__(self, hostname, port):
        """
        Who cares about this documentation.

        :param hostname: IP Address
        :param port: Port
        """
        self.hostname = hostname
        self.port = port
        self._stop = False
        self._data_ready = threading.Event()
        self._thread = threading.Thread(target=self._run, args=())
        self._thread.daemon = True
        self._thread.start()

    def receive(self, timeout=12000.0):
        """
        Get the latest image.

        :param timeout: Time until this stops running from inactivity from image hub.
        :return: None
        """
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
        """
        End server.

        Might do nothing right now, I'm not sure.
        :return: None
        """
        self._stop = True


if __name__ == "__main__":
    server = Server()
    server.start()
