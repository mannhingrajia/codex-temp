import cv2
import zmq
import time

cap = cv2.VideoCapture("fake_data/flyover.mp4")
server_ip = "127.0.0.1"
context = zmq.Context()
data_pub = context.socket(zmq.PUB)
data_pub_address = f"tcp://{server_ip}:5555"
data_pub.bind(data_pub_address)
context.setsockopt(zmq.LINGER, 1)

while True:
    ret, frame = cap.read()
    timestamp = time.time_ns() * 1000  # in ms since epoch
    if not ret:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ret, frame = cap.read()
    frame = cv2.resize(frame, dsize=(960, 540))
    ret, jpg_buffer = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
    data = {
        "image": jpg_buffer.tolist(),
        "timestamp": timestamp,
        "type": "img"
    }
    data_pub.send_json(data)
