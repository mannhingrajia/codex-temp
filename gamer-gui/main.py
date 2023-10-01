"""
Steps in order to run PySide6 and QT Designer:
 - remember to create a requirements text file - python 3.9.13
 - enter into the terminal: pip install pyside6
 - to run the QT Designer: pyside6-designer
 - save whatever window you create into the project file name it is as .ui file
 - use terminal to convert UI file to a PY file: pyside6-uic gamergui.ui -o ui_gamergui.py
 - now there should be a py file in the project
"""
# Python built-ins
import colorsys
import copy
import datetime
import logging
import os
import sys
from math import atan2, degrees
from threading import Thread
from time import sleep
import json
import queue
from pathlib import Path

# Third-party libraries
import cv2
import imutils
import numpy as np
from PySide6 import QtCore, QtWidgets
from PySide6.QtCore import QObject, QEvent, Qt
from PySide6.QtGui import QImage, QPixmap, QPalette, QColor
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QApplication,
    QPlainTextEdit,
    QFrame,
    QSizePolicy,
)
import redis

# local imports
import triangulation
from utils.fake_generator import generator, fake_data_gen
from ui_gamergui import Ui_MainWindow
import redis_lib
import plane_pub
import canonicalization
import time


def contrasting_hsv_finder(hsv):
    """
    Returns a hsv value that has good contrast with the input hsv value
    """
    avg_brightness = hsv[2] / 2 + hsv[1] / 2
    h, s, v = hsv[0], hsv[1], hsv[2]
    if s < 100:
        v = 100
    elif avg_brightness > 127:
        v = max(0, v - 100)
    else:
        v = min(255, v + 100)
    return h, s, v


def get_hex_at_point(image, x, y):
    """
    gets the RGB value from the image pixels at the selected coordinates and converts it to hex
    """
    colorsB, colorsG, colorsR = image[y, x, 0:3]
    return "#%02x%02x%02x" % (colorsR, colorsG, colorsB)


def hsv_to_rgb(h, s, v):
    """Converts hsv to rgb"""
    r, g, b = colorsys.hsv_to_rgb(h / 255, s / 255, v / 255)
    return r * 255, g * 255, b * 255


def get_hsv_at_point(image, x, y):
    """
    gets the RGB value from the image pixels at the selected coordinates and converts it to HSV
    """
    colorsB, colorsG, colorsR = image[y, x, 0:3]
    hsv_value = np.uint8([[[colorsB, colorsG, colorsR]]])
    return cv2.cvtColor(hsv_value, cv2.COLOR_BGR2HSV)


def get_centroid(hsv_img, hsv, logger):
    """
    Main centroid function that returns the centroid of the object clicked in an image
    - Used in QMainFrameLabel
    """
    maxHSV = np.array([hsv[0][0][0] + 10, 255, 255], np.uint8)
    minHSV = np.array([hsv[0][0][0] - 10, 0, 200], np.uint8)
    frame_threshed = cv2.inRange(hsv_img, minHSV, maxHSV)
    debug = False

    if debug:
        cv2.imshow("frame_threshed", frame_threshed)
        cv2.imshow("hsv_img", hsv_img)

    cnts = cv2.findContours(
        frame_threshed.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    cnts = imutils.grab_contours(cnts)

    max_float = float("-inf")
    try:
        c = cnts[0]
    except IndexError:
        logger.error(
            "No contours found for centroid, so switch to manual mode by pressing 'c'"
        )
        return
    for ct in cnts:
        if cv2.contourArea(ct) > max_float:
            max_float = cv2.contourArea(ct)
            c = ct
    M = cv2.moments(c)
    max_float = -1000000000
    if cv2.contourArea(c) > max_float:
        # calculate x,y coordinate of center
        try:
            cX = int((M["m10"] / M["m00"]) + 0.5)
            cY = int((M["m01"] / M["m00"]) + 0.5)
        except ZeroDivisionError:
            print("ZeroDivisionError: Centroid not found")
            cX, cY = 0, 0
        # return the x,y
        return cX, cY


def annotate_centroid(img, xy, hsv, text):
    # put text and highlight the center
    hsv_arr = [hsv[0][0][0], hsv[0][0][1], hsv[0][0][2]]
    # change the color of the centroid to create contrast
    h, s, v = contrasting_hsv_finder(hsv_arr)
    r, g, b = hsv_to_rgb(h, s, v)
    x, y = xy
    cv2.circle(img, (x, y), 5, (r, g, b), -1)
    cv2.putText(
        img, text, (x - 32, y - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2
    )


def cv_image_to_pixmap(frame):
    """Putting an image into a QLabel is complicated, so this function does some of it for you"""
    image = QImage(
        frame, frame.shape[1], frame.shape[0], frame.strides[0], QImage.Format_RGB888
    )
    return QPixmap.fromImage(image)


class QPlainTextEditLogger(logging.Handler):
    """Class that makes the Python logging module also log to the text edit box."""

    def __init__(self, parent: QFrame):
        super(QPlainTextEditLogger, self).__init__()

        self.widget = QPlainTextEdit(parent)
        self.widget.setLayout(parent.layout())
        self.widget.setReadOnly(True)

    def emit(self, record):
        msg = self.format(record)
        self.widget.appendPlainText(msg)

    def write(self, m):
        pass


class GamerGui(QMainWindow):
    """Main application code"""

    # graph_signal = QtCore.Signal(object)
    data_signal = QtCore.Signal()
    images_signal = QtCore.Signal()
    video_signal = QtCore.Signal()
    image = None
    xy = None
    angle = None

    class TimelineLabel(QLabel):
        """
        Label object that gets put into the timeline at the bottom. Has the timestmap, and the image in two sizes
        """

        def __init___(self):
            super(QLabel).__init__()
            self.timestamp, self.frame_medium, self.frame_small = None, None, None

        # idk what proper practice is, but I had to do this for some reason
        def real_init(self, timestamp, frame_medium, frame_small):
            self.timestamp = timestamp
            self.frame_medium = frame_medium
            self.frame_small = frame_small

    class BinLabel(QLabel):
        """Label used once we save something to the bin. Has the required things to calculate the x algorithm result"""

        def __init___(self):
            super(QLabel).__init__()
            self.timestamp, self.angle, self.colour = None, None, None

        def real_init(self, timestamp, angle, colour):
            self.timestamp: int = timestamp
            self.angle: float = angle
            self.colour: str = colour

    def big_picture_click_event(self, event):
        """
        Sets the xy coordinates of the clicked image and uses a plethora of pre-existing functions to find the
        centroid of the object and set it to the QMainFrameLabel. Sets self.xy so that saving would save those coords.
        """
        if not self.picked_tl_label:
            return
        image = self.picked_tl_label.frame_medium

        # the image might not be filling the viewport, so compensate by doing some math
        viewport_size = self.ui.video_area.size()
        image_size = image.shape
        x_offset = (viewport_size.width() - image_size[1]) // 2
        y_offset = (viewport_size.height() - image_size[0]) // 2

        x = int(event.position().x()) - x_offset
        y = int(event.position().y()) - y_offset
        temp_img = copy.deepcopy(image)
        hsv = get_hsv_at_point(temp_img, x, y)
        hsv_img = cv2.cvtColor(temp_img, cv2.COLOR_BGR2HSV)
        if self.centroid_snapping:
            self.xy = get_centroid(hsv_img, hsv, self.logger)
            annotate_centroid(temp_img, self.xy, hsv, "centroid")
        else:
            self.xy = x, y
            annotate_centroid(temp_img, self.xy, hsv, "clicked")
        self.ui.video_area.setPixmap(cv_image_to_pixmap(temp_img))
        self.image = copy.deepcopy(temp_img)

    def __init__(self, parent=None):
        super(GamerGui, self).__init__(parent=parent)
        self.static_lat = 42
        self.static_long = -42
        self.timestamp = None
        self.frame = None

        self.fake_data = False  # controls if we're listening to mercury or just using fake data from gamer gui repo
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.statusBar().hide()

        self.ui.video_area.setMouseTracking(True)
        self.ui.video_area.mousePressEvent = self.big_picture_click_event

        self.generator = generator()

        self.images_signal.connect(self.update_timeline)

        self.selected_bin = 1
        self.predictions_sent_count = 0
        self.center_predictions_sent_count = 0

        self.chosen_lat_long = None

        self.ui.state_select_dropdown.addItems(
            ["", "STOP", "PREFLIGHT", "IDLE", "COLLECT"]
        )

        # set onclicks for timeline images and buttons
        self.ui.timeline.itemClicked.connect(self.timeline_clicked)

        self.ui.capture_image_button.clicked.connect(self.plane_capture_image)

        self.ui.set_state_button.clicked.connect(self.plane_set_state)

        self.ui.load_static_button.clicked.connect(self.load_static_lat_long)

        self.ui.load_prediction_button.clicked.connect(self.load_prediction_lat_long)

        # self.ui.send_target_drop_button.clicked.connect(self.plane_send_target_drop)
        self.ui.send_target_drop_button.clicked.connect(
            self.force_drop
        )  # we are not arming at comp, just force drop

        self.ui.manual_load_button.clicked.connect(self.manual_load_lat_long)

        self.ui.force_drop_button.clicked.connect(self.force_drop)

        # key press reaction setup
        self.eventFilter = GamerGuiKeyPressFilter(parent=self)
        self.installEventFilter(self.eventFilter)

        self.bins = [
            self.ui.bin_1_shelf,
            self.ui.bin_2_shelf,
            self.ui.bin_3_shelf,
            self.ui.bin_4_shelf,
        ]
        self.bin_labels = [
            self.ui.bin1_label,
            self.ui.bin2_label,
            self.ui.bin3_label,
            self.ui.bin4_label,
        ]

        logs_dir = Path("logs")
        
        if not logs_dir.exists():
            logs_dir.mkdir()
            
        log_path = logs_dir / (datetime.datetime.now().strftime("%m-%d-%Y, %H_%M_%S") + ".log") 

        # initialize logging to log to log file, stdout, and the log area of ui
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
            handlers=[
                logging.FileHandler(log_path),
                logging.StreamHandler(),
                QPlainTextEditLogger(self.ui.logging_area),
            ],
        )
        self.logger = logging.getLogger()

        self.set_current_bin()
        self.picked_tl_label = None
        self.image_queue = queue.Queue()
        try:
            self.redis = redis_lib.GGuiRedis(
                host="127.0.0.1",
                port=6379,
                decode_responses=True,
                socket_keepalive=True,
            )
            self.listener = self.redis.pubsub()
            self.listener.subscribe("image")
        except redis.exceptions.ConnectionError:
            self.logger.error("Could not connect to redis. Is it running?")
            sys.exit(1)
        self.centroid_snapping = True

        # read images from redis and put them in threadsafe queue
        img_read_thread = Thread(target=self.read_images_to_buffer, daemon=True)
        img_read_thread.start()

        # take them out at a slower rate and put them in the timeline
        timeline_filling_thread = Thread(
            target=self.read_images_from_buffer, daemon=True
        )
        timeline_filling_thread.start()
        self.showFullScreen()  # fullscreen
        self.showMaximized()  # fullscreen

        self.plane_pub = plane_pub.GroundToPlanePub()

    def set_current_bin(self, previous=None):
        """
        Selects the current bin and sets the label to show that it is selected, while also unselecting the previous
        bin if there was one"""

        if previous:
            self.bin_labels[previous - 1].setText(f"Bin {previous}")
        self.logger.info(f"Switched to bin {self.selected_bin}")
        self.bin_labels[self.selected_bin - 1].setText(f">>Bin {self.selected_bin}<<")

    def save_current_pic_to_bin(self):
        """
        Saves current picture in the main area to a bin along with the flight data, also calculates the angle the
        centroid makes with the center of the frame. Stores this all in a BinLabel() for later retrieval.
        """
        if not self.picked_tl_label:
            self.logger.warning("Can't save because no image is chosen!")
            return
        if not self.xy:
            self.logger.warning("Can't save because no centroid has been chosen!")
            return

        # 1. get the timestamp to pass through to the BinLabel
        label: GamerGui.TimelineLabel = self.picked_tl_label
        picked_timestamp = label.timestamp

        # 2. get the angle of the centroid to the center to give to BinLabel
        image_center = (
            label.frame_medium.shape[1] // 2,
            label.frame_medium.shape[0] // 2,
        )
        image_width_height = (
            label.frame_medium.shape[1],
            label.frame_medium.shape[0],
        )  # inelegant but who cares
        grid_converted_y = image_width_height[1] - self.xy[1]
        grid_converted_x = self.xy[0]
        self.logger.info(
            f"Centroid: {self.xy}, image center: {image_center}, grid converted: {grid_converted_x}, {grid_converted_y}"
        )
        ydiff = grid_converted_y - image_center[1]
        xdiff = grid_converted_x - image_center[0]
        angle = degrees(atan2(ydiff, xdiff))
        self.logger.info(
            "ydiff: "
            + str(ydiff)
            + ", xdiff: "
            + str(xdiff)
            + ", angle: "
            + str(angle)
            + " degrees"
        )

        # 3. get the hex code of the colour of the centroid to give to BinLabel
        hsv = get_hex_at_point(label.frame_medium, self.xy[0], self.xy[1])

        # make the bin label, supply it with the timestamp, angle,  and add it to the current bin
        new_label = self.BinLabel()
        new_label.real_init(picked_timestamp, angle, hsv)
        frame_small = cv2.resize(
            self.image, dsize=(154, 87)
        )  # self.image has the centroid drawn on it, label.frame_medium does not
        new_label.setPixmap(cv_image_to_pixmap(frame_small))
        self.bins[self.selected_bin - 1].addWidget(new_label)
        self.xy = None  # reset this so future images can't be saved with old centroids

    def send_current_bin(self):
        """Gets the angle and timestamp of the two images in the current bin, fetches the flight data from Redis
        using the timestamp, and then runs the x algorithm and finally publishes to Redis
        """
        num_widgets_in_selected_bin = self.bins[self.selected_bin - 1].count()
        if num_widgets_in_selected_bin != 2:
            self.logger.info(
                f"Wrong number of images in bin {self.selected_bin} to run algorithm: "
                f"{num_widgets_in_selected_bin}"
            )
            return
        widget1: GamerGui.BinLabel = self.bins[self.selected_bin - 1].itemAt(0).widget()
        widget2: GamerGui.BinLabel = self.bins[self.selected_bin - 1].itemAt(1).widget()
        angle1, timestamp1 = widget1.angle, widget1.timestamp
        angle2, timestamp2 = widget2.angle, widget2.timestamp
        self.logger.info(
            f"Angle, timestamp for images 1 and 2: {angle1}, {timestamp1}, {angle2}, {timestamp2}"
        )
        lat1, long1, bearing1 = self.redis.get_gps_data_from_timestamp(timestamp1)
        lat2, long2, bearing2 = self.redis.get_gps_data_from_timestamp(timestamp2)
        self.logger.info(
            f"Lat, long, bearing for images 1 and 2: {lat1}, {long1}, {bearing1}, {lat2}, {long2}, {bearing2}"
        )
        # convert the angle from usual four quadrant to 0 at the top,
        #  90 at the right, -90 at the left, -180 or 180 at the bottom so it can just be added to the bearing
        useful_angle1 = -angle1 + 90
        useful_angle2 = -angle2 + 90

        bearing_1_total = (bearing1 + useful_angle1) % 360
        bearing_2_total = (bearing2 + useful_angle2) % 360

        # run the triangulation using the data
        intersect = triangulation.intersection_point(
            (lat1, long1), bearing_1_total, (lat2, long2), bearing_2_total
        )
        self.logger.info(f"Intersect: {intersect}")
        lat = intersect.lat
        long = intersect.lon
        if not canonicalization.gps_make_sense(lat, long):
            self.logger.warning(f"Intersect {intersect} is not sensible!")
        target_name = f"g{self.predictions_sent_count}"
        lat, long = canonicalization.lat_long_to_degrees_e7(lat, long)
        prediction_dict = {
            "lat": lat,
            "long": long,
            "human": True,
            "colour": widget1.colour,
            "name": target_name,
        }
        self.redis.publish("target_prediction", json.dumps(prediction_dict))
        self.redis.hset("target_prediction", target_name, json.dumps(prediction_dict))
        self.predictions_sent_count += 1

    def force_drop(self):
        """Sends signal to plane to force servo open"""
        self.logger.info("Asking plane to force drop")
        self.plane_pub.force_drop()

    def use_current_frame_as_prediction(self):
        tl_label = self.picked_tl_label
        if not tl_label:
            self.logger.warning("No image is chosen!")
            return
        timestamp = tl_label.timestamp
        lat, long_, bearing = self.redis.get_gps_data_from_timestamp(timestamp)
        target_name = f"k{self.center_predictions_sent_count}"
        prediction_dict = {
            "lat": lat,
            "long": long_,
            "human": True,
            "colour": "#000000",
            "name": target_name,
        }
        self.logger.info("Sent prediction under name " + target_name)
        self.redis.publish("target_prediction", json.dumps(prediction_dict))
        self.redis.hset("target_prediction", target_name, json.dumps(prediction_dict))
        self.center_predictions_sent_count += 1

    def plane_capture_image(self):
        self.logger.info("Requesting single image capture")
        self.plane_pub.capture()

    def plane_set_state(self):
        state_requested = self.ui.state_select_dropdown.currentText()
        if state_requested is None or state_requested == "":
            self.logger.info("Invalid state requested!")
            return
        self.logger.info(f"Asking plane to switch to {state_requested} state.")
        self.plane_pub.set_state(state_requested)

    def load_static_lat_long(self):
        self.logger.info("Loading static lat long")
        lat, long = canonicalization.lat_long_to_degrees_e7(
            self.static_lat, self.static_long
        )
        self.chosen_lat_long = (lat, long)
        self.ui.current_prediction_label.setText(f"Lat, long: {self.chosen_lat_long})")
        self.logger.info(f"Static lat long set to {self.chosen_lat_long}")

    def load_prediction_lat_long(self):
        prediction_key = self.ui.prediction_entry_text.text()
        # v for vision, g for ggui, k for k just choose this frame, h for hardcoded grid
        if (
            prediction_key is None
            or prediction_key == ""
            or prediction_key[0] not in ["v", "g", "k", "h"]
        ):
            self.logger.info("Invalid prediction key!")
            return
        lat, long = self.redis.get_prediction_lat_long_from_redis(prediction_key)
        lat_deg, long_deg = canonicalization.lat_long_to_degrees_not_e7(lat, long)
        if not canonicalization.gps_make_sense(lat_deg, long_deg):
            self.logger.warning(
                f"prediciton lat long don't make sense: {lat_deg}, {long_deg}"
            )
            # return
        lat, long = canonicalization.lat_long_to_degrees_e7(lat, long)
        self.chosen_lat_long = (lat, long)
        self.ui.current_prediction_label.setText(f"Lat, long: {self.chosen_lat_long})")
        self.logger.info(f"Prediction lat long set to {self.chosen_lat_long}")

    def plane_send_target_drop(self):
        if self.chosen_lat_long is None:
            self.logger.info("No lat long chosen, can't send!")
            return
        self.logger.info(f"Requesting target drop at {self.chosen_lat_long}")
        self.plane_pub.set_target(self.chosen_lat_long[0], self.chosen_lat_long[1])

    def manual_load_lat_long(self):
        lat = self.ui.lat_line_edit.text()
        long = self.ui.long_line_edit.text()
        if (
            lat is None
            or long is None
            or lat == ""
            or long == ""
            or lat == "0"
            or long == "0"
        ):
            self.logger.info("Invalid lat long!")
            return
        try:
            lat = float(lat)
            long = float(long)
        except ValueError:
            self.logger.info("Can't convert lat long to float!")
            return
        if not canonicalization.gps_make_sense(lat, long):
            self.logger.warning(f"Manual lat long don't make sense: {lat}, {long}")
            # return
        lat, long = canonicalization.lat_long_to_degrees_e7(lat, long)
        self.chosen_lat_long = (lat, long)
        self.ui.current_prediction_label.setText(f"Lat, long: {self.chosen_lat_long})")
        self.logger.info(f"Manual lat long set to {self.chosen_lat_long}")

    def delete_last_of_current_bin(self):
        """Deletes last image of selected bin"""
        chosen_h_layout = self.bins[self.selected_bin - 1]
        if chosen_h_layout.count() == 0:
            self.logger.info("Can't delete from empty bin!")
            return
        end_index = chosen_h_layout.count() - 1
        widget = chosen_h_layout.itemAt(end_index)
        widget.widget().setParent(
            None
        )  # if this line isn't here, the image lingers because main window adopts it
        chosen_h_layout.removeItem(widget)
        # to kill a widget for real you have to set its parent to None too

    def read_images_to_buffer(self):
        """
        Thing running in separate thread that updates the current image and data and emits images signal to update timeline.
        Can either use fake data or real data from redis pubsub
        """
        if self.fake_data:
            while True:
                timestamp, frame = next(self.generator, (None, None))
                self.image_queue.put((timestamp, frame))
                sleep(0.05)
        else:
            # real data from redis
            while True:
                try:
                    for message in self.listener.listen():
                        if message.get("data") == 1:
                            print("Skipped starter messages from redis pubsub")
                            continue
                        image_dict = json.loads(message.get("data"))
                        image = np.asarray(image_dict.get("image"), dtype="uint8")
                        frame = cv2.imdecode(image, -1)
                        timestamp = image_dict.get("time")
                        self.image_queue.put((timestamp, frame))
                        # print("Received image from Redis")
                except Exception as e:
                    # redis crashed, reopen it
                    self.logger.info(f"Redis crashed, reopening it.")
                    import time

                    time.sleep(2)
                    self.redis = redis_lib.GGuiRedis(
                        host="127.0.0.1",
                        port=6379,
                        decode_responses=True,
                        socket_keepalive=True,
                    )
                    self.listener = self.redis.pubsub()
                    self.listener.subscribe("image")

    def read_images_from_buffer(self):
        while True:
            try:
                timestamp, frame = self.image_queue.get(block=False)
            except:
                continue
            self.timestamp = timestamp
            self.frame = frame
            self.images_signal.emit()
            sleep(0.1)  # 0.2 good too

    @QtCore.Slot()
    def update_timeline(self):
        """
        Called when image signal is fired. Gets the next image and data and adds it to the timeline in a TimelineLabel
        """

        if self.frame is None:
            return

        # convert opencv image to rgb, and resize. Medium frame is for display, smaller
        # frame is for the timeline and bins
        frame_medium = cv2.resize(
            self.frame, dsize=(800, 450)
        )  # 960, 540 if you can, but can be too wide
        frame_medium = cv2.cvtColor(frame_medium, cv2.COLOR_BGR2RGB)
        frame_small = cv2.resize(frame_medium, dsize=(192, 108))  # 128,72

        # instantiate custom widget to store data, frame, and Qlabel
        new_label = self.TimelineLabel()
        new_label.real_init(self.timestamp, frame_medium, frame_small)

        # the way to show an image is to make a QImage, convert to a pixmap, first and then set the label pixmap to it
        image = cv_image_to_pixmap(frame_small)
        new_label.setPixmap(image)
        new_label.setMargin(5)

        # now that we have the new_label, put it into the timeline
        # to do this you make a QListWidgetItem, insert it into the timeline,
        # and then set its widget to the new_label
        list_widget_item = QtWidgets.QListWidgetItem()
        list_widget_item.setSizeHint(new_label.sizeHint())
        self.ui.timeline.insertItem(0, list_widget_item)
        self.ui.timeline.setItemWidget(list_widget_item, new_label)

    def timeline_clicked(self, item: QtWidgets.QListWidgetItem):
        """When a timeline item is clicked, show the image in the video area"""
        label: GamerGui.TimelineLabel = self.ui.timeline.itemWidget(item)

        # tell other functions that we've picked this label
        self.picked_tl_label: GamerGui.TimelineLabel = label

        # set the video area to the image in the label
        frame = label.frame_medium
        image = cv_image_to_pixmap(frame)
        self.ui.video_area.setPixmap(image)


class GamerGuiKeyPressFilter(QObject):
    """Responds to keypresses across the whole app."""

    def eventFilter(self, widget: GamerGui, event):
        if event.type() == QEvent.ShortcutOverride:
            text = event.text()
            if event.modifiers():
                text = (
                    event.keyCombination().key().name
                )  # .decode(encoding="utf-8") may be required later
                print(f"Modifier? {event.modifiers()} + {text}")
                if (
                    event.modifiers() == Qt.ControlModifier
                    and event.key() == Qt.Key.Key_F
                ):
                    widget.showNormal()
            if text in ["1", "2", "3", "4", "5"]:
                previous = widget.selected_bin
                widget.selected_bin = int(text)
                widget.set_current_bin(previous)
            elif text == "s":
                # save current image to bin
                widget.save_current_pic_to_bin()
            elif text == "x":
                # delete current bin's latest image
                widget.delete_last_of_current_bin()
            elif text == "g":
                # confirms that a bin looks good, sends prediction to target_prediction topic
                widget.send_current_bin()
            elif text == "k":
                widget.use_current_frame_as_prediction()
            elif text == "c":
                # update UI to tell user if centroid snapping is on or off
                if widget.centroid_snapping:
                    widget.ui.controls.setText(
                        "1-5: Bin select   |   S: Save   |   X: delete    |    C: Centroid snap: Off"
                    )
                else:
                    widget.ui.controls.setText(
                        "1-5: Bin select   |   S: Save   |   X: delete    |    C: Centroid snap: On"
                    )
                widget.centroid_snapping = not widget.centroid_snapping
                widget.logger.info(
                    f"Centroid snapping is now {'ON' if widget.centroid_snapping else 'OFF'}"
                )
        return False


def set_text_colour(app: QApplication, colour: str):
    palette = app.palette()
    text_color = QColor(colour)
    palette.setColor(QPalette.Text, text_color)
    palette.setColor(QPalette.ButtonText, text_color)
    palette.setColor(QPalette.WindowText, text_color)
    app.setPalette(palette)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    set_text_colour(app, "black")
    window = GamerGui()
    window.show()
    sys.exit(app.exec())
