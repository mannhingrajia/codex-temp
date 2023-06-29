import cv2
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from random import randint
import time
import os.path as path
import os
import pickle
import math

# import paho.mqtt.client as mqtt
import redis
import json
import pygeodesy
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from yolov7.angel import Angel
from queue import Queue
from threading import Thread

# from multiprocessing import Queue
# from multiprocessing import shared_memory
# from multiprocessing import Process


class DEFAULTS:
    average_lat = 31.9686
    average_alt = 215  # Height from sea level [m]
    debug = True
    show_result = True
    thresh = 10
    noise_atten = 50


class COLOURS:
    # Threshold values in HSV for classifying a disk's colour
    # Any colour not in this range is considered to be "other"

    blue_high = np.array([255, 255, 255])
    blue_low = np.array([0, 0, 0])

    red_high = np.array([255, 255, 255])
    red_low = np.array([0, 0, 0])

    orange_high = np.array([255, 255, 255])
    orange_low = np.array([0, 0, 0])

    green_high = np.array([255, 255, 255])
    green_low = np.array([0, 0, 0])

    yellow_high = np.array([255, 255, 255])
    yellow_low = np.array([0, 0, 0])

    purple_high = np.array([255, 255, 255])
    purple_low = np.array([0, 0, 0])


class DiskList:
    # stupid object that is a list of disks so that pickle can picklify a list of objects
    def __init__(self, disks):
        self.disks = disks


# Converting lat/long to cartesian
class Disk:
    def __init__(self, id, x, y, colour):
        self.id = id
        self.x = x
        self.y = y
        self.colour = colour


class DetectedDisk:
    """
    Class to store representations of a detected disk.
    Currently these come from a basic computer vision script, but eventually will come from a machine learning model

    Future work includes identifying which cluster each disk belongs to, in order to more efficienly run
    the processing algorithm.
    """

    def __init__(self, id, x, y, angle, colour):
        self.id = id
        self.x = x
        self.y = y
        self.angle = angle
        self.colour = colour

    def __eq__(self, other):
        if isinstance(other, self.__class__):
            return self.id == other.id

    def __ne__(self, other):
        return not self.__eq__(other)


class PredictedLandingZone:
    """
    Class to store representations of a predicted landing zone, which come from two detected disks being run through the
    processing algorithm. Lat and Lon both come from the cartesian positions of the disks and could have accumulated errors due to
    the approximation we use for the conversion.
    """

    def __init__(self, id, lat, lon, colour):
        self.id = id
        self.lat = lat
        self.lon = lon
        self.colour = colour


plots = True
pickle_file_name = "points.pickle"
pickle_file_path = path.join(
    path.dirname(path.dirname(path.abspath(__file__))), pickle_file_name
)
print(f"Will save disks to {pickle_file_path}")
if path.isfile(pickle_file_path):
    os.remove(pickle_file_path)


def x_algorithm(x1, y1, theta1, x2, y2, theta2):
    """
    Geometry at the core of the X algorithm, written in a separate function cause I tried to make it run faster but failed lol.
    Takes in the relative cartesian position of the camera from the starting point and the angles between the camera and the disks.
    Returns the relative cartesian position of the landing zone from the starting point, to be converted to GPS coordinates.

    A better breakdown of how this works can be seen in the x.py script.
    """

    m1 = -np.tan(theta1)
    m2 = -np.tan(theta2)
    if m1 == m2:
        return None, None

    x = ((y2 - m2 * x2) - (y1 - m1 * x1)) / (m1 - m2)
    y = m1 * x + (y1 - m1 * x1)

    if x > 10000 or x < -10000:
        if False:
            print("Found outlier")
            print(f"t1:{theta1} t2:{theta2}")
            print(f"x1:{x1} y1:{y1} x2:{x2} y2:{y2}")
            print(f"disk:{detected_disk.id} disk2: {detected_disk.id}")

        return None, None

    return -x, y


def on_connect(client, userdata, flags, rc):
    """Connect to MQTT broker, subscribe to Atlas topic"""
    print("Connected with result code: " + str(rc))
    client.subscribe("topic/atlas")


def on_message(userdata, client, msg):
    """Callback function for when a message is received from Atlas"""
    print(msg.topic + " " + str(msg.payload))
    data = json.loads(msg.payload)

    global data_packet
    data_packet = atlas_classes.AtlasDataPacket(
        data["latitude"], data["longitude"], data["altitude"], None
    )


class Vision:
    """
    An object that will be created in the ground telemetry script
    the "analyze" function should be called on every loop and takes in the newest frame and set of flight data, specifically GPS coordinates.
    these values will be converted to a relative plane location in meters (cartesian) and processed into a predicted landing zone.

    These predicted landing zones can be used by get_predcitions() to get a list of landing zones based on kmeans clustering, which represent our
    final predictions. The one with lowest standard deviation should be used as the landing zone we send the PADA to.

    The pipeline is as follows:

    Image --[detect]-->
    List of detected disks (meters relative to start) --[process]-->
    List of predicted locations (GPS locations) --[get_predictions]-->
    Center of cluster of predicted locations ---> PADA
    #@TODO write this out better
    """

    def __init__(self, lat_0, lon_0):
        self.lat_0 = lat_0
        self.lon_0 = lon_0

        self.detected_disks = []
        self.landing_zones = []
        # @TODO make this a list of objects

        self.estimated_x = []
        self.estimated_y = []
        self.colours = []
        self.first_detect = True
        self.angel = Angel()
        self.angel.setup()

    def analyze(self, image, lat, lon):
        """ """

        # convert the current lat lon into relative cartesian to the starting point
        h, w, _ = image.shape
        x, y = self.__gps2cartesian(lat, lon)

        # iterate through all detections
        for cX, cY in self.angel.predict(image):
            # print(cX, cY)
            if cX is None:
                return

            # line between disk and center of frame

            v1 = np.array([cX - w / 2, cY - h / 2])
            v2 = np.array([1, 0])
            dot = np.dot(v1, v2)
            det = v1[0] * v2[1] - v1[1] * v2[0]

            # angle between disk and center of frame
            # angle = np.arctan2(cY - h/2, cX - w/2)
            angle = math.atan2(det, dot)

            # maybe this is hacky but it works
            if angle < 0:
                angle += 2 * np.pi

            # record colur of disk, the current gps reading, and the angle
            colour = [
                int(image[cY, cX][0]),
                int(image[cY, cX][1]),
                int(image[cY, cX][2]),
            ]
            cv2.line(image, (int(w / 2), int(h / 2)), (cX + 1, cY + 1), (0, 0, 255), 3)

            detected_disk = DetectedDisk(
                len(self.detected_disks),
                round(x.real, 7),
                round(y.real, 7),
                round(angle, 4),
                colour,
            )

            # @TODO: Identify which disk is which
            # This can rely on the colour of the disk and position. We only want to iterate on the same disk for our process loop.

            # x and y are the relative position of the plane, these will be used to calculate the relative positions of the disks
            if self.first_detect:
                self.detected_disks.append(detected_disk)
                self.first_detect = False

                # process this disk
            else:
                self.process(detected_disk)
                # self.detected_disks.append(detected_disk)
                self.detected_disks.append(detected_disk)

            if DEFAULTS.debug:
                cv2.imshow(
                    "input",
                    cv2.resize(
                        image,
                        (int(1920 / 2), int(1080 / 2)),
                        interpolation=cv2.INTER_AREA,
                    ),
                )
                cv2.waitKey(1)

                # self.plot()

        return detected_disk

    def process(self, rds, detected_disk):
        """
        Takes current detected disk and runs it against all the ones we've previously recorded in order to generate new predicted points.
        """

        # run the X algorithm against every recorded disk and add the results to memory
        if len(self.detected_disks) > 2:
            x1, y1, theta1, colour1 = (
                detected_disk.x,
                detected_disk.y,
                detected_disk.angle,
                detected_disk.colour,
            )

            for disk in self.detected_disks:
                if colour1 == disk.colour:
                    x2, y2, theta2 = disk.x, disk.y, disk.angle
                    x, y = x_algorithm(x1, y1, theta1, x2, y2, theta2)

                    if x is None:
                        continue

                    lat, lon = self.__cartesian2gps(x, y)

                    landing_zone = PredictedLandingZone(
                        len(self.landing_zones), lat, lon, disk.colour
                    )
                    self.landing_zones.append(landing_zone)

                    prediction_dict = {
                        "lat": lat,
                        "long": lon,
                        "human": False,
                        "colour": hex_colour(disk.colour),
                    }

                    rds.publish("target_prediction", json.dumps(prediction_dict))

        # uncomment to add a useless line of dots

        # for disk in disks:
        #     estimated_x.append(disk.lat)
        #     estimated_y.append(disk.lon)
        #     colours.append((0,0,0))

    def plot(self):
        # Intended for debugging only
        ys = []
        xs = []
        colours = []

        for landing_zone in self.landing_zones:
            x, y = self.__gps2cartesian(landing_zone.lat, landing_zone.lon)

            xs.append(x / 10.0)
            ys.append(y / 10.0)
            colours.append(
                self.__invert_colour(self.__flip_colour(landing_zone.colour))
            )

        plt.title("Predicted Landing Zones")
        plt.xlabel("Relative Horizontal Displacement (m)")
        plt.ylabel("Relative Vertical Displacement (m)")
        plt.scatter(ys, xs, c=np.array(colours) / 255.0, marker=".")
        # plt.pause(0.005)
        plt.show()

    def get_predictions(self):
        """
        Uses stats to generate a final list of the landing zones based on the list of predicted landing zones.
        """

        latitudes = []
        longitudes = []
        colours = []

        print(len(self.landing_zones), "landing zones detected")
        for landing_zone in self.landing_zones:
            latitudes.append(landing_zone.lat)
            longitudes.append(landing_zone.lon)
            colours.append(self.__flip_colour(landing_zone.colour))

        # find the prediction clusters and their distributions
        try:
            X = np.zeros((len(latitudes), 2))
            X[:, 0] = np.array(latitudes)
            X[:, 1] = np.array(longitudes)

            # Determine how many clusters there are
            range_n_clusters = range(2, 11)
            silhouette_avg = []
            for potential_num_clusters in range_n_clusters:
                # initialise kmeans
                kmeans = KMeans(n_clusters=potential_num_clusters, n_init=10)
                kmeans.fit(X)
                cluster_labels = kmeans.labels_

                # silhouette score
                silhouette_avg.append(silhouette_score(X, cluster_labels))

            # Plot the silhouette analysis graph
            if plots:
                plt.plot(range_n_clusters, silhouette_avg)
                plt.xlabel("Values of K")
                plt.ylabel("Silhouette score")
                plt.title("Silhouette analysis For Optimal k")
                plt.show()

            optimal_cluster_num = silhouette_avg.index(max(silhouette_avg))

            print(silhouette_avg)
            num_clusters = range_n_clusters[optimal_cluster_num]

            kmeans = KMeans(
                range_n_clusters[optimal_cluster_num], random_state=0, n_init=10
            ).fit(X)
            print("the number of clusters is " + str(num_clusters))
            cluster_centers = kmeans.cluster_centers_
            cluster_labels = kmeans.labels_
            # print(cluster_labels)

            disk_list = []
            for cluster_index in range(num_clusters):
                # print(f"indexes of points in cluster {cluster_index}: {np.where(cluster_labels==cluster_index)[0]}")
                # get the index in our data (estimated_x or y) that are in certain clusters so we can match the colour
                index = np.where(cluster_labels == cluster_index)[0][0]
                cluster_colour = colours[index]
                cluster_center = cluster_centers[cluster_index]
                disk_list.append(
                    Disk(
                        cluster_index,
                        cluster_center[0],
                        cluster_center[1],
                        cluster_colour,
                    )
                )
                print(
                    f"Colour: {cluster_colour}, location: {cluster_centers[cluster_index]}"
                )

            disk_list_obj = DiskList(disk_list)

            with open(pickle_file_path, "wb") as f:
                pickle.dump(disk_list_obj, f)
            print(f"Wrote {num_clusters} disks to {pickle_file_path}")

        except ValueError:
            kmeans = KMeans(1, random_state=0).fit(X)
            print("the number of clusters is 1")
            print(kmeans.cluster_centers_)

        # Closes all the frames
        if DEFAULTS.show_result:
            plt.scatter(latitudes, longitudes, c=np.array(colours) / -255.0, marker=".")

            for cluster_index in range(num_clusters):
                plt.scatter(
                    cluster_centers[cluster_index][0],
                    cluster_centers[cluster_index][1],
                    c=[(0, 0, 0)],
                    marker="x",
                )

            plt.show()

        cv2.destroyAllWindows()
        # generate_video(lon, lat, 10)

    def __flip_colour(self, colour):
        # flips the b and r in a 3-tuple

        return (colour[2], colour[1], colour[0])

    def __invert_colour(self, colour):
        # inverts the colour in a 3-tuple

        return (colour[0], 255 - colour[1], colour[2])

    def __gps2cartesian(
        self, lat, lon, avelat=DEFAULTS.average_lat, alt=DEFAULTS.average_alt
    ):
        """
        Takes in two GPS positions and calculates the cartesian distances between them

        rough radius for plane in fort worth, texas = 6372.394

        R  = √ [ (r1² * cos(B))² + (r2² * sin(B))² ] / [ (r1 * cos(B))² + (r2 * sin(B))² ]
        B  = Latitude
        r1 = radius at equator
        r2 = radius at pole
        """

        starting_lat = self.lat_0
        starting_lon = self.lon_0

        # return x, y
        radiusatlocation = math.sqrt(
            (
                (
                    (((6378.137**2) * math.cos(avelat)) ** 2)
                    + ((6356.752**2) * math.sin(avelat)) ** 2
                )
            )
            / (
                ((6378.137 * math.cos(avelat)) ** 2)
                + ((6356.752 * math.sin(avelat)) ** 2)
            )
        )

        # print('Radius in m at location =', radiusatlocation)

        x = radiusatlocation * (lon - starting_lon) * (math.pi / 180) * 1000
        y = radiusatlocation * (lat - starting_lat) * (math.pi / 180) * 1000

        return x, y

    def __cartesian2gps(
        self, x, y, avelat=DEFAULTS.average_lat, alt=DEFAULTS.average_alt
    ):
        # just the opposite of gps2cartesian

        starting_lat = self.lat_0
        starting_lon = self.lon_0

        radiusatlocation = math.sqrt(
            (
                (
                    (((6378.137**2) * math.cos(avelat)) ** 2)
                    + ((6356.752**2) * math.sin(avelat)) ** 2
                )
            )
            / (
                ((6378.137 * math.cos(avelat)) ** 2)
                + ((6356.752 * math.sin(avelat)) ** 2)
            )
        )

        # print('Radius in m at location =', radiusatlocation)

        lon = x / (radiusatlocation * (math.pi / 180) * 1000) + starting_lon
        lat = y / (radiusatlocation * (math.pi / 180) * 1000) + starting_lat

        return lon, lat


def hex_colour(rgb):
    return "#%02x%02x%02x" % rgb


def analyse_frame(rds, vis, q):
    while True:
        if not q.empty():
            tup = q.get()
            lat, long, bearing = get_gps_data_from_timestamp(rds, tup[1])
            vis.process(rds, vis.analyze(tup[0], lat, long))
            print("frame analysed")
        else:
            time.sleep(0.05)


def get_gps_data_from_timestamp(rds, timestamp):
    """
    Find the closest timestamp key in the 'gps' hash in Redis and get its value
    """
    # Find the closest timestamp less than or equal to the given timestamp
    lower_timestamp, lower_data = rds.xrange(
        "gps", min="-", max=str(timestamp), count=1
    )[0]
    # Find the closest timestamp greater than the given timestamp
    upper_timestamp, upper_data = rds.xrange(
        "gps", min=str(timestamp), max="+", count=1
    )[0]

    # redis adds -0 to the end of the stream ids for some reason
    lower_timestamp, upper_timestamp = int(lower_timestamp[:-2]), int(
        upper_timestamp[:-2]
    )
    # get latitude, longitude, bearing from the data
    lower_lat, lower_long, lower_bearing = (
        float(lower_data.get("latitude")),
        float(lower_data.get("longitude")),
        float(lower_data.get("bearing")),
    )
    upper_lat, upper_long, upper_bearing = (
        float(upper_data.get("latitude")),
        float(upper_data.get("longitude")),
        float(upper_data.get("bearing")),
    )
    # interpolate between the two points using timestamp
    lat = lower_lat + (upper_lat - lower_lat) * (timestamp - lower_timestamp) / (
        upper_timestamp - lower_timestamp
    )
    long = lower_long + (upper_long - lower_long) * (timestamp - lower_timestamp) / (
        upper_timestamp - lower_timestamp
    )
    bearing = lower_bearing + (upper_bearing - lower_bearing) * (
        timestamp - lower_timestamp
    ) / (upper_timestamp - lower_timestamp)
    return lat, long, bearing


class VisionWorker(Thread):
    def __init__(self, queue, rds, vis):
        Thread.__init__(self)
        self.q = queue
        self.rds = rds
        self.vis = vis

    def run(self):
        while True:
            if not self.q.empty():
                tup = self.q.get()
                lat, long, bearing = get_gps_data_from_timestamp(self.rds, tup[1])
                self.vis.process(self.rds, self.vis.analyze(tup[0], lat, long))
                print("frame analysed")
            else:
                time.sleep(0.05)


def main():
    """initializing data queue for processing"""
    q = Queue()

    lat_0 = 32.7554883
    lon_0 = -97.3307658

    # initialize vision object at starting coordinates
    vis = Vision(lat_0, lon_0)

    rds = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)
    listener = rds.pubsub()
    listener.subscribe("image")

    # p = Process(target=analyse_frame, args=(rds, vis, q))
    # p.start()

    worker = VisionWorker(q, rds, vis)
    worker.start()

    for message in listener.listen():
        if message.get("data") == 1:
            print("Skipped starter messages from redis pubsub")
            continue
        image_dict = json.loads(message.get("data"))
        image = np.asarray(image_dict.get("image"), dtype=np.uint8)
        image = cv2.imdecode(image, -1)
        timestamp = image_dict.get("time")
        frame = image
        q.put((frame, timestamp))
        print("image added to queue")
        time.sleep(0.05)


if __name__ == "__main__":
    main()
