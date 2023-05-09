import zmq
import time

context1 = zmq.Context()
socket1 = context.socket(zmq.PUB)
socket1.bind("tcp://*:5556")

context = zmq.Context()
socket2 = context.socket(zmq.SUB)
socket2.connect("tcp://192.168.4.13:5556")
socket2.setsockopt_string(zmq.SUBSCRIBE, "")

count = -1
while(1):
    count += 1
    time.sleep(0.5)
    print(f"sending {count}")
    socket1.send_string(str(count))
    print(f"recieved {socket2.recv()}")