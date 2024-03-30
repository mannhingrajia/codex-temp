import time
import zmq
import threading
from ubcaerodesign.networking import make_zmq_socket

server_ip = "144.126.213.3"
server_port_send = 5555
server_port_receive = 5557


def send_ping(server_ip, server_port, server_status):
    ping_pub = make_zmq_socket(server_ip, server_port, "ping_sender", "connect", "pub")
    while not server_status.is_set():
        try:
            ping_pub.send_string("PING")
        except Exception as e:
            print(f"Failed to send PING: {e}")
        time.sleep(0.5)


def receive_ping(server_ip, server_port, server_status):
    ping_sub = make_zmq_socket(
        server_ip, server_port, "ping_receiver", "connect", "sub"
    )
    ping_sub.setsockopt(zmq.RCVTIMEO, 1000)  # wait 1s to see if server is running
    while not server_status.is_set():
        try:
            message = ping_sub.recv_string()
            if message:
                print("Server is running")
                server_status.set()
        except zmq.Again:
            print("Server not running")
            server_status.set()


if __name__ == "__main__":
    server_status = threading.Event()

    send_thread = threading.Thread(
        target=send_ping, args=(server_ip, server_port_send, server_status), daemon=True
    )
    receive_thread = threading.Thread(
        target=receive_ping,
        args=(server_ip, server_port_receive, server_status),
        daemon=True,
    )

    send_thread.start()
    receive_thread.start()

    send_thread.join()
    receive_thread.join()
