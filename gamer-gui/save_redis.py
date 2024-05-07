"""Save gps stream and target_prediction hash data from Redis to csv file."""

import redis

import csv
import datetime
from pathlib import Path
import json


def save_redis_data():
    flight_data_path = Path(__file__).resolve().parent / "flight_data"
    date = datetime.datetime.now().strftime("%B %dth %Y %I,%M %p-redis")
    data_path = flight_data_path / date
    data_path.mkdir(parents=True, exist_ok=True)

    r = redis.Redis(host="localhost", port=6379, decode_responses=True)

    # get gps data from redis stream
    gps_data = r.xrange("gps", "-", "+")
    gps_keys = ["alt", "lat", "lon"]
    gps_file_name = data_path / "gps.csv"

    print(f"Saving GPS stream to {gps_file_name}")
    with open(gps_file_name, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp"] + gps_keys)
        for data_point in gps_data:
            timestamp = int(data_point[0][:-2])
            data = []
            for key in gps_keys:
                data.append(float(data_point[1][key]))
            writer.writerow([timestamp] + data)

    # get target prediction data from redis hash
    target_prediction_data = r.hgetall("target_prediction")
    target_keys = ["name", "lat", "long"]
    target_prediction_file_name = data_path / "target_prediction.csv"

    print(f"Saving target prediction hash to {target_prediction_file_name}")
    with open(target_prediction_file_name, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=target_keys)
        writer.writeheader()
        for h_key in sorted(target_prediction_data.keys()):
            data = []
            data_dict = json.loads(target_prediction_data[h_key])
            writer.writerow(data_dict)


if __name__ == "__main__":
    save_redis_data()
