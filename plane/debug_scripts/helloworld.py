"""This script is for bare minimum testing with a rasp pi"""
# import zmq
# context = zmq.Context()
# socket = context.socket(zmq.SUB)
# socket.connect("tcp://192.168.4.1:5556")
# socket.setsockopt_string(zmq.SUBSCRIBE, "")
# import time
# context = zmq.Context()
# socket2 = context.socket(zmq.PUB)
# socket2.bind("tcp://192.168.4.13:5556")
# count = 0
# while True:
#     print(socket.recv())
#     count += 1
#     time.sleep(0.5)
#     print(count)
#     socket2.send_string(str(count))
#
#
import zmq
import time
context = zmq.Context()
socket = context.socket(zmq.PUB)
socket.bind("tcp://192.168.4.13:5556")

count = -1
while(1):
    count += 1
    time.sleep(0.5)
    print(count)
    socket.send_string(str(count))
