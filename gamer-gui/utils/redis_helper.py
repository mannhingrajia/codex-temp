"""Small separate library for Redis operations, to take some stuff out of main.py"""

import redis
import json
from multiprocessing import Process


class GGuiRedis(redis.Redis):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    # image queue helpers
    def enqueue_image(self, queue_name, image_data):
        """Enqueues an image into the specified Redis queue."""
        self.lpush(queue_name, json.dumps(image_data))

    def dequeue_image(self, queue_name):
        """Dequeues an image from the specified Redis queue."""
        data = self.rpop(queue_name)
        if data:
            return json.loads(data)
        return None

    # important because the queue often doesn't clear itself on force close or crash, so it pulls out stale data
    def clear_queue(self, queue_name="image_queue"):
        """Clears all data from a specified Redis queue."""
        self.delete(queue_name)
        print(f"Redis queue '{queue_name}' cleared.")

    # gps stream helper
    def get_gps_data_from_timestamp(self, timestamp):
        """
        Find the closest timestamp key in the 'gps' hash in Redis and get its value
        """
        # Find the closest timestamp less than or equal to the given timestamp using xrange

        lower_timestamp, lower_data = self.xrange(
            "gps", min="-", max=str(timestamp), count=1
        )[0]
        # Find the closest timestamp greater than the given timestamp
        upper_timestamp, upper_data = self.xrange(
            "gps", min=str(timestamp), max="+", count=1
        )[0]
        # redis adds -0 to the end of the stream ids for some reason
        lower_timestamp, upper_timestamp = int(lower_timestamp[:-2]), int(
            upper_timestamp[:-2]
        )
        # get latitude, longitude, bearing from the data
        try:
            lower_lat, lower_long = (
                float(lower_data.get("lat")),
                float(lower_data.get("long")),
            )
            upper_lat, upper_long = (
                float(upper_data.get("lat")),
                float(upper_data.get("long")),
            )
        except TypeError:  # happens when some of the data is None
            return None, None
        # interpolate between the two points using timestamp
        lat = lower_lat + (upper_lat - lower_lat) * (timestamp - lower_timestamp) / (
            upper_timestamp - lower_timestamp
        )
        long = lower_long + (upper_long - lower_long) * (
            timestamp - lower_timestamp
        ) / (upper_timestamp - lower_timestamp)
        return lat, long

    def get_gps_data_between_timestamps(self, timestamp1, timestamp2, max_samples=25):
        """
        Get the most relevant GPS data before, between, and after two timestamps.
        """
        first_timestamp = min(timestamp1, timestamp2)
        second_timestamp = max(timestamp1, timestamp2)

        gps_data = []
        for _, data in self.xrange(
            "gps", min=str(first_timestamp), max=str(second_timestamp)
        ):
            try:
                lat, long = float(data.get("lat")), float(data.get("long"))
                gps_data.append((lat, long))
            except TypeError:
                continue

        # Downsample gps data to 25 points
        num_samples = len(gps_data)
        if num_samples > max_samples:
            gps_data = gps_data[:: num_samples // max_samples]

        return gps_data

    def get_prediction_lat_long_from_redis(self, key):
        """
        Get the prediction from redis, which is a list of dictionaries
        """
        prediction = self.hget("target_prediction", key)
        if prediction is None:
            print(f"No prediction found for key {key}")
        prediction = json.loads(prediction)
        return prediction.get("lat"), prediction.get("long")
