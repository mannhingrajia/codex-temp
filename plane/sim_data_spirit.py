import csv
import zmq
import time
import imutils
import cv2

# https://drive.google.com/drive/u/1/folders/1LwmfS82JmeuY8Av3KBaij8NPsVk1SXbd
# download images from above link and put in sim_images folder
if __name__ == "__main__":
    # create zmq fake plane pub
    server_ip = "127.0.0.1"
    context = zmq.Context()

    # Plane publisher socket (send flight data)
    data_pub = context.socket(zmq.PUB)
    data_pub_address = f"tcp://{server_ip}:{5555}"
    print(f"Publishing to {data_pub_address}")
    data_pub.bind(data_pub_address)
    context.setsockopt(zmq.LINGER, 1)
    # read data from innovators.csv
    with open("fake_data/innovators.csv", "r") as f:
        reader = csv.reader(f, delimiter="|")
        # skip header row
        next(reader)
        # iterate over each row and print
        for row in reader:
            if row == []:
                continue
            image_id = row[-1]
            if image_id not in ["266", "295", "319", "334"]:
                continue
            data = {
                "type": "gps",
                "altitude": float(row[0][:-2]),
                "latitude": float(row[1]),
                "longitude": float(row[2]),
                "bearing": float(row[5][:-1]),
                "timestamp": time.time_ns() // 1000000,
            }
            print("sending data")
            data_pub.send_json(data)
            time.sleep(0.1)
            image_id = row[-1]
            image_path = f"sim_images/image{image_id}.png"
            frame = cv2.imread(image_path)
            frame = imutils.resize(frame, width=960)
            JPEG_QUALITY = 80
            ret, jpg_buffer = cv2.imencode(
                ".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY]
            )
            img_data = {
                "type": "img",
                "image": jpg_buffer.tolist(),
                "timestamp": time.time_ns() // 1000000,
            }
            data_pub.send_json(img_data)
            time.sleep(0.1)
