"""
Main file for the Gamer GUI. This is the file that should be run to start the GUI.
Currently it is a mishmash of plane controls and the actual meat of the GraphX algorithm, allowing the user to
select the centroid of targets to send to some algorithm.
"""

# Python built-ins
import copy
import datetime
import logging
import sys
from math import atan2, degrees
from threading import Thread
from time import sleep
import json
import queue
from pathlib import Path
import multiprocessing
import ctypes
import platform
import argparse

# Third-party libraries
import cv2
import numpy as np
from PySide6 import QtCore, QtWidgets, QtGui
from PySide6.QtCore import QObject, QEvent, Qt
from PySide6.QtGui import QPalette, QColor, QPixmap
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QApplication,
    QTextEdit,
    QSizePolicy,
)
from PySide6.QtGui import QPixmap, QMouseEvent
import redis
from PIL import Image
import io
import base64

# local imports
import utils.plane_pub as plane_pub
from utils import gps, graphX
from utils.image_helper import (
    cv_image_to_pixmap,
    annotate_centroid,
    get_centroid,
    get_hex_at_point,
    get_hsv_at_point,
)
import utils.redis_helper as redis_helper
from ubcaerodesign.networking import make_zmq_socket

from ui_gamergui import Ui_MainWindow
from serial_radio import get_ports, select_serial_port, read_and_write_serial

from angel.angel import Angel

from server_image_reader import read_images


class GamerGui(QMainWindow):
    """Main application code"""

    # graph_signal = QtCore.Signal(object)
    data_signal = QtCore.Signal()
    images_signal = QtCore.Signal()
    video_signal = QtCore.Signal()
    image = None
    xy = None
    angle = None
    timestamp = None
    frame = None
    static_lat = 42
    static_long = -42
    chosen_lat_long = None
    predictions_sent_count = 0
    center_predictions_sent_count = 0
    centroid_snapping = True

    # doesn't exist unless on Windows
    if platform.system() == "Windows":
        myappid = "ubcaerodesigntaskbaricon"
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    def __init__(self, parent=None):
        """Initialize Gamer GUI"""
        super(GamerGui, self).__init__(parent=parent)
        self.setWindowFlag(Qt.FramelessWindowHint)  # deletes entire title bar

        self.window_title = QLabel("UBC AeroDesign Gamer GUI", self)

        # angel set-up
        self.angel = Angel()
        self.angel.setup()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.statusBar().hide()

        self.logger = self.setup_logging()

        # set pixmaps
        self.ui.textlogo.setPixmap(QPixmap("gamer-gui/assets/textlogo.png"))
        self.ui.close_button.setIcon(QtGui.QIcon("gamer-gui/assets/close.png"))
        self.ui.minimize_button.setIcon(QtGui.QIcon("gamer-gui/assets/minimize.png"))

        # Connect signals to slots
        self.ui.close_button.clicked.connect(self.window_close)
        self.ui.minimize_button.clicked.connect(self.window_minimize)

        # react to mouse clicks on the main area
        self.ui.image_area.setMouseTracking(True)
        self.ui.image_area.mousePressEvent = self.big_picture_click_event

        self.images_signal.connect(self.update_gallery)

        # set on-click events for gallery images and buttons
        self.ui.gallery.itemClicked.connect(self.gallery_clicked)

        # plane control buttons
        # self.ui.capture_image_button.clicked.connect(self.plane_capture_image)
        self.ui.state_select_dropdown.addItems(["", "STOP", "IDLE", "COLLECT"])
        self.ui.set_state_button.clicked.connect(self.plane_set_state)
        self.ui.load_static_button.clicked.connect(self.load_static_lat_long)
        self.ui.load_prediction_button.clicked.connect(self.load_prediction_lat_long)
        # review near comp based on what our arming behaviour is

        self.ui.send_target_drop_button.clicked.connect(
            self.force_drop
        )  # we are not arming at comp, just force drop
        self.ui.manual_load_button.clicked.connect(self.manual_load_lat_long)
        self.ui.force_drop_slider.setMaximum(100)
        self.ui.force_drop_slider.valueChanged.connect(self.check_force_drop)

        # key press reaction setup
        self.eventFilter = GamerGuiKeyPressFilter(parent=self)
        self.installEventFilter(self.eventFilter)

        self.picked_tl_label = None
        self.image_queue = queue.Queue()
        try:
            self.redis = redis_helper.GGuiRedis(
                host="127.0.0.1",
                port=6379,
                decode_responses=True,
                socket_keepalive=True,
                health_check_interval=30,
            )
            self.listener = self.redis.pubsub()
            self.listener.subscribe("image")
        except redis.exceptions.ConnectionError:
            self.logger.error("Could not connect to redis. Is it running?")
            sys.exit(1)

        # make minnie publisher server
        try:
            self.minnie_pub = make_zmq_socket(
                "127.0.0.1", 6001, "gamer-gui-minnie", "connect", "pub"
            )
            self.logger.info("Connected to minnie")
        except Exception as e:
            self.logger.error(f"Could not connect to minnie: {e}")
        # read images from redis and put them in threadsafe queue
        img_read_thread = Thread(target=self.read_images_to_buffer, daemon=True)
        img_read_thread.start()

        # take them out at a slower rate and put them in the gallery
        gallery_filling_thread = Thread(
            target=self.read_images_from_buffer, daemon=True
        )
        gallery_filling_thread.start()
        self.showNormal()  # if we're fullscreen, popups from image stitching won't show properly
        self.showMaximized()  # fill screen, allow opencv popup

        # self.plane_pub = plane_pub.ServerGroundToPlanePub() # if publishing to server
        self.plane_pub = plane_pub.SerialGroundToPlane(
            self.redis
        )  # if publishing to serial

        self.logger.info("GamerGUI initialized")

    def window_close(self):
        self.close()
        sys.exit(0)

    def window_minimize(self):
        self.showMinimized()

    def setup_logging(self):
        """Set up logger to log to a file, the logging area of the UI, and stdout."""
        logs_dir = Path("logs")

        if not logs_dir.exists():
            logs_dir.mkdir()

        log_path = logs_dir / (
            datetime.datetime.now().strftime("%m-%d-%Y, %H_%M_%S") + ".log"
        )

        # initialize logging to log to log file, stdout, and the log area of ui
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
            handlers=[
                logging.FileHandler(log_path),
                logging.StreamHandler(),
                QPlainTextEditLogger(self.ui.logging_scroll_container),
            ],
        )
        return logging.getLogger()

    # the principal functions below are laid out somewhat in the order in which images go through Gamer GUI
    def read_images_to_buffer(self):
        """
        Function running in separate thread that fetches images to put in a queue.
        Can either use fake data or real data from redis pubsub.
        """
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
                self.logger.error(f"Redis crashed, reopening it: {e}")
                import time

                time.sleep(2)
                self.redis = redis_helper.GGuiRedis(
                    host="127.0.0.1",
                    port=6379,
                    decode_responses=True,
                    socket_keepalive=True,
                )
                self.listener = self.redis.pubsub()
                self.listener.subscribe("image")

    def read_images_from_buffer(self):
        """
        Function constantly reading images from the queue in a thread, storing them in variable and triggering the
        signal that updates the gallery.
        """
        while True:
            try:
                timestamp, frame = self.image_queue.get(block=False)
            except Exception:
                # queue is empty, but this happens a lot so don't log anything otherwise segfault
                continue
            self.timestamp = timestamp
            self.frame = frame
            self.images_signal.emit()
            sleep(0.1)  # 0.2 good too

    @QtCore.Slot()
    def update_gallery(self):
        """
        Called when image signal is fired. Gets the next image and data and adds it to the gallery in a GalleryImage
        """

        if self.frame is None:
            return

        # convert opencv image to rgb, and resize. Medium frame is for display,
        # smaller frame is for the gallery and staging area
        frame_medium = cv2.resize(
            self.frame, dsize=(800, 450)
        )  # 960, 540 if you can, but can be too wide
        frame_medium = cv2.cvtColor(frame_medium, cv2.COLOR_BGR2RGB)
        frame_small = cv2.resize(frame_medium, dsize=(192, 108))  # 128,72

        # instantiate custom widget to store data, frame, and Qlabel
        new_label = GalleryImage(self.timestamp, frame_medium, frame_small)

        # the way to show an image is to make a QImage, convert to a pixmap, first and then set the label pixmap to it
        image = cv_image_to_pixmap(frame_small)
        new_label.setPixmap(image)
        new_label.setMargin(5)

        # now that we have the new_label, put it into the gallery
        # to do this you make a QListWidgetItem, insert it into the gallery,
        # and then set its widget to the new_label
        list_widget_item = QtWidgets.QListWidgetItem()
        list_widget_item.setSizeHint(new_label.sizeHint())
        self.ui.gallery.insertItem(0, list_widget_item)
        self.ui.gallery.setItemWidget(list_widget_item, new_label)

    def gallery_clicked(self, item: QtWidgets.QListWidgetItem):
        """When a gallery image is clicked, show the image in the main image area"""
        label: GalleryImage = self.ui.gallery.itemWidget(item)

        # add a small delay to prevent double clicks
        sleep(0.075)

        # tell other functions that we've picked this label
        self.picked_tl_label: GalleryImage = label

        # set the image area to the image in the label
        frame = label.frame_medium

        # frame is the image being predicted
        # coordinates = list(self.angel.predict(frame))

        # if len(coordinates) != 0:
        #     coordinates_tuple = coordinates[0]
        #
        # # the image might not be filling the image_area, so compensate by doing some math
        # viewport_size = self.ui.image_area.size()
        # image_size = frame.shape
        # x_offset = (viewport_size.width() - image_size[1]) // 2
        # y_offset = (viewport_size.height() - image_size[0]) // 2
        #
        # hsv = get_hsv_at_point(frame, x_offset, y_offset)
        #
        # if len(coordinates) != 0:
        #     self.xy = coordinates_tuple
        #     annotate_centroid(frame, self.xy, hsv, "centroid")
        #
        self.ui.image_area.setPixmap(cv_image_to_pixmap(frame))
        self.image = copy.deepcopy(frame)

    def big_picture_click_event(self, event):
        """
        Sets the xy coordinates of the clicked image and uses a plethora of pre-existing functions to find the
        centroid of the object and set it to the QMainFrameLabel. Sets self.xy so that saving would save those coords.
        """
        if not self.picked_tl_label:
            return
        image = self.picked_tl_label.frame_medium

        # the image might not be filling the image_area, so compensate by doing some math
        viewport_size = self.ui.image_area.size()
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
        self.ui.image_area.setPixmap(cv_image_to_pixmap(temp_img))
        self.image = copy.deepcopy(temp_img)

    def stage_current_pic(self):
        """
        Saves current picture in the main area to a staging area along with the flight data, also calculates the angle
        the centroid makes with the center of the frame. Stores this all in a StagingImage() for later retrieval.
        """
        if not self.picked_tl_label:
            self.logger.warning("Can't save because no image is chosen!")
            return
        if not self.xy:
            self.logger.warning("Can't save because no centroid has been chosen!")
            return

        num_images_staged = self.ui.staging_area.count()
        if num_images_staged == 2:
            self.logger.warning("Can't save because image limit of 2 is reached!")
            return

        # 1. get the timestamp to pass through to the StagingImage
        label: GalleryImage = self.picked_tl_label
        picked_timestamp = label.timestamp
        frame_medium = label.frame_medium

        # 2. get the hex code of the colour of the centroid to give to StagingImage
        hsv = get_hex_at_point(label.frame_medium, *self.xy)

        centroid_coords = self.xy

        # 3. make a staging image with all the data and add it to the staging area
        new_label = StagingImage(picked_timestamp, hsv, centroid_coords, frame_medium)
        frame_small = cv2.resize(
            self.image, dsize=(382, 216)
        )  # self.image has the centroid drawn on it, label.frame_medium does not
        new_label.setPixmap(cv_image_to_pixmap(frame_small))
        self.ui.staging_area.addWidget(new_label)
        self.xy = None  # reset this so future images can't be saved with old centroids

    def delete_staged_image(self, index):
        """
        Deletes either the first or last image depending on user input. If index = 2, it deletes the last image,
        if index = 1 it deletes the first image, if there is only one image, it deletes it.
        """
        n_staged_images = self.ui.staging_area.count()
        if n_staged_images == 0:
            self.logger.info("Can't delete from empty staging area!")
            return
        if n_staged_images == 1 and index == 2:
            index = 1
        end_index = index - 1
        widget = self.ui.staging_area.itemAt(end_index)
        widget.widget().setParent(None)

    def commit_staged_images(self):
        """
        Gets timestamps of the two images in the staging area, fetches the flight data from Redis
        using the timestamp, and then runs the graphX algorithm, adds target to redis, publishes to Minnie for verification.
        """
        if self.ui.staging_area.count() != 2:
            self.logger.info(
                "Wrong number of images in staging area to run the X algorithm"
            )
            return
        self.logger.info("Creating composite image...")
        widget1: StagingImage = self.ui.staging_area.itemAt(0).widget()
        widget2: StagingImage = self.ui.staging_area.itemAt(1).widget()

        frame1 = widget1.original_frame
        frame2 = widget2.original_frame
        timestamp1 = widget1.timestamp
        timestamp2 = widget2.timestamp

        self.logger.info(f"timestamp for images 1 and 2: {timestamp1}, {timestamp2}")
        lat1, long1 = self.redis.get_gps_data_from_timestamp(timestamp1)
        lat2, long2 = self.redis.get_gps_data_from_timestamp(timestamp2)

        self.logger.info(
            f"Lat, long for images 1 and 2: {lat1}, {long1}, {lat2}, {long2}"
        )
        if lat1 is None or lat2 is None:
            self.logger.warning(
                "No GPS data found for one or both of the timestamps, can't run the X algorithm"
            )
            return
        # image stitcher called here to get the stitched image to send to minnie for verification
        img_stitcher = ImageStitcherApp(frame1, frame2, self.logger)
        img_1_center = img_stitcher.img1_center_xy
        img_2_center = img_stitcher.img2_center_xy
        centroid_center = img_stitcher.target_centroid_xy
        stitched_image = img_stitcher.stitched_image

        reference_point1 = {
            "gps": [lat1, long1],
            "pixel": [img_1_center[0], img_1_center[1]],
        }
        reference_point2 = {
            "gps": [lat2, long2],
            "pixel": [img_2_center[0], img_2_center[1]],
        }
        unknown_point = {
            "gps": [None, None],
            "pixel": [centroid_center[0], centroid_center[1]],
        }

        lat, long = graphX.calculate_unknown_gps_point(
            reference_point1, reference_point2, unknown_point
        )
        target_name = f"g{self.predictions_sent_count}"
        self.logger.info(f"Prediction {target_name}: {[lat, long]}")
        if not gps.gps_make_sense(lat, long):
            self.logger.warning(f"Prediction {[lat, long]} is not sensible!")
        lat, long = gps.lat_long_to_degrees_e7(lat, long)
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

        # convert to PIL image
        byte_arr = io.BytesIO()
        stitched_image_pil = cv2.cvtColor(stitched_image, cv2.COLOR_BGR2RGB)
        stitched_image_pil = Image.fromarray(stitched_image_pil)
        width, height = stitched_image_pil.size
        stitched_image_pil.save(byte_arr, format="PNG")
        base64_image = base64.b64encode(byte_arr.getvalue()).decode("utf-8")

        top_left = {"gps": [None, None], "pixel": [0, height]}
        bottom_left = {"gps": [None, None], "pixel": [0, 0]}
        top_right = {"gps": [None, None], "pixel": [width, height]}

        top_left["gps"] = graphX.calculate_unknown_gps_point(
            reference_point1, reference_point2, top_left
        )
        bottom_left["gps"] = graphX.calculate_unknown_gps_point(
            reference_point1, reference_point2, bottom_left
        )
        top_right["gps"] = graphX.calculate_unknown_gps_point(
            reference_point1, reference_point2, top_right
        )
        data = [
            {
                "type": "reference_point1",
                "gps_lat": reference_point1["gps"][0],
                "gps_long": reference_point1["gps"][1],
            },
            {
                "type": "reference_point2",
                "gps_lat": reference_point2["gps"][0],
                "gps_long": reference_point2["gps"][1],
            },
            {
                "type": "top_left",
                "gps_lat": top_left["gps"][0],
                "gps_long": top_left["gps"][1],
            },
            {
                "type": "bottom_left",
                "gps_lat": bottom_left["gps"][0],
                "gps_long": bottom_left["gps"][1],
            },
            {
                "type": "top_right",
                "gps_lat": top_right["gps"][0],
                "gps_long": top_right["gps"][1],
            },
            {"type": "composite_image", "image": base64_image},
        ]
        self.minnie_pub.send_json(data)
        self.logger.info("Sent data to minnie")

    def check_force_drop(self, value):
        if value == self.ui.force_drop_slider.maximum():
            self.force_drop()

    def force_drop(self):
        """Sends signal to plane to force servo open"""
        self.logger.info("Asking plane to force drop")
        self.plane_pub.force_drop()

    def use_current_frame_as_prediction(self):
        """
        Alternate method, just find an image where a target is close to center of frame and send its coordinates
        to the plane.
        """
        tl_label = self.picked_tl_label
        if not tl_label:
            self.logger.warning("No image is chosen!")
            return
        timestamp = tl_label.timestamp
        lat, long_ = self.redis.get_gps_data_from_timestamp(timestamp)
        if lat is None:
            self.logger.warning(f"No GPS data found for timestamp: {timestamp}!")
            return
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
        """Ask plane to capture a single image for testing the connection."""
        self.logger.info("Requesting single image capture")
        self.plane_pub.capture()

    def plane_set_state(self):
        """Set the state of the plane, if valid."""
        state_requested = self.ui.state_select_dropdown.currentText()
        if state_requested is None or state_requested == "":
            self.logger.info("Invalid state requested!")
            return
        self.logger.info(f"Asking plane to switch to {state_requested} state.")
        self.plane_pub.set_state(state_requested)

    def load_static_lat_long(self):
        """Load the static lat long, for the static target flight rounds."""
        self.logger.info("Loading static lat long")
        lat, long = gps.lat_long_to_degrees_e7(self.static_lat, self.static_long)
        self.chosen_lat_long = (lat, long)

        self.ui.lat_line_edit.setText(str(self.chosen_lat_long[0]))
        self.ui.long_line_edit.setText(str(self.chosen_lat_long[1]))

        self.logger.info(f"Static lat long set to {self.chosen_lat_long}")

    def load_prediction_lat_long(self):
        """Load a prediction from the redis database, for the dynamic target flight rounds."""
        prediction_key = self.ui.prediction_entry_text.text()
        # v for vision, g for ggui, k for k just choose this frame, h for hardcoded grid
        if (
            prediction_key is None
            or prediction_key == ""
            or prediction_key[0] not in ["v", "g", "k", "h"]  # TODO review these
        ):
            self.logger.info("Invalid prediction key!")
            return
        lat, long = self.redis.get_prediction_lat_long_from_redis(prediction_key)
        lat_deg, long_deg = gps.lat_long_to_degrees_not_e7(lat, long)
        if not gps.gps_make_sense(lat_deg, long_deg):
            self.logger.warning(
                f"prediction lat long don't make sense: {lat_deg}, {long_deg}"
            )
            # return
        lat, long = gps.lat_long_to_degrees_e7(lat, long)
        self.chosen_lat_long = (lat, long)

        self.ui.lat_line_edit.setText(str(self.chosen_lat_long[0]))
        self.ui.long_line_edit.setText(str(self.chosen_lat_long[1]))

        self.logger.info(f"Prediction lat long set to {self.chosen_lat_long}")

    def plane_send_target_drop(self):
        """
        Sends plane drop coordinates. Possibly arms the plane, possibly drops it right away, should decide later.
        """
        if self.chosen_lat_long is None:
            self.logger.info("No lat long chosen, can't send!")
            return
        self.logger.info(f"Requesting target drop at {self.chosen_lat_long}")
        self.plane_pub.set_target(self.chosen_lat_long[0], self.chosen_lat_long[1])

    def manual_load_lat_long(self):
        """
        Manually typing in lat and long in an emergency.
        """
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
        if not gps.gps_make_sense(lat, long):
            self.logger.warning(f"Manual lat long don't make sense: {lat}, {long}")
            # return
        lat, long = gps.lat_long_to_degrees_e7(lat, long)
        self.chosen_lat_long = (lat, long)

        self.ui.lat_line_edit.setText(str(self.chosen_lat_long[0]))
        self.ui.long_line_edit.setText(str(self.chosen_lat_long[1]))

        self.logger.info(f"Manual lat long set to {self.chosen_lat_long}")


# A few helpers
class GamerGuiKeyPressFilter(QObject):
    """Responds to keyboard input across the whole app. Couldn't find a way to put this in the class fsr."""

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
                ):  # exit fullscreen
                    widget.showNormal()
            elif text == "s":
                widget.stage_current_pic()
            elif text == "x":
                widget.delete_staged_image(2)
            elif text == "z":
                widget.delete_staged_image(1)
            elif text == "g":
                # confirms that staging area, sends prediction to target_prediction topic
                widget.commit_staged_images()
            elif text == "k":
                widget.use_current_frame_as_prediction()
            elif text == "c":
                # update UI to tell user if centroid snapping is on or off
                if widget.centroid_snapping:
                    widget.ui.controls.setText(
                        "S: Stage  |   Z/X: delete 1st/2nd image    |    C: Centroid snap: Off"
                    )
                else:
                    widget.ui.controls.setText(
                        "S: Stage  |   Z/X: delete 1st/2nd image    |    C: Centroid snap: On"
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


class QPlainTextEditLogger(logging.Handler):
    """Class that makes the Python logging module also log to the text edit box."""

    def __init__(self, parent):
        super().__init__()

        self.widget = QTextEdit()
        self.widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.widget.setStyleSheet(
            "color: white;\n background-color: #0D1B28; \n border-radius: 5px;"
        )
        parent.setWidget(self.widget)
        self.widget.setReadOnly(True)

    def emit(self, record):
        msg = self.format(record)
        self.widget.append(msg)

    def write(self, m):
        pass


class GalleryImage(QLabel):
    """
    Label object that gets put into the gallery at the bottom. Has the timestmap, and the image in two sizes
    """

    def __init__(self, timestamp, frame_medium, frame_small):
        super().__init__()
        self.timestamp = timestamp
        self.frame_medium = frame_medium
        self.frame_small = frame_small


class StagingImage(QLabel):
    """
    Label used once we save something to the staging area.

    Should store the required information to pass to the x algorithm. This requirement may change.
    """

    def __init__(self, timestamp, colour, centroid, original_frame):
        super().__init__()
        self.timestamp = timestamp
        self.colour = colour
        self.centroid = centroid
        self.original_frame = original_frame


class ImageStitcherApp:
    """
    Class to stitch two images and allow the user to click on the centroid.
    """

    def __init__(self, img_1: np.array, img_2: np.array, logger: logging.Logger):
        self.logger = logger
        self.img_1 = img_1.copy()
        self.img_2 = img_2.copy()
        self.stitched_image = None
        self.img1_center_xy = None
        self.img2_center_xy = None
        self.target_centroid_xy = None
        self.window_name = "Image Stitcher, Click Centroid and Enter"
        self.stitch_images_and_find_centers(img_1, img_2)
        cv2.namedWindow(self.window_name)
        cv2.setMouseCallback(self.window_name, self.mouse_callback)
        while True:
            # Display the image with the dot
            image_to_display = self.stitched_image.copy()

            if self.target_centroid_xy is not None:
                cv2.circle(
                    image_to_display, self.target_centroid_xy, 5, (0, 255, 0), -1
                )  # Draw a green dot
            image_to_display = cv2.cvtColor(image_to_display, cv2.COLOR_RGB2BGR)
            cv2.imshow(self.window_name, image_to_display)

            # Check for 's' key press to break the loop
            key = cv2.waitKey(1) & 0xFF
            # enter key exits image, but only if we've clicked a center
            if key == 13 and self.target_centroid_xy is not None:
                break

        cv2.destroyAllWindows()

    def stitch_images_and_find_centers(self, image1, image2):
        image1_gray = cv2.cvtColor(image1, cv2.COLOR_BGR2GRAY)
        image2_gray = cv2.cvtColor(image2, cv2.COLOR_BGR2GRAY)
        # back to colour so we can add coloured dots
        image1 = cv2.cvtColor(image1_gray, cv2.COLOR_GRAY2BGR)
        image2 = cv2.cvtColor(image2_gray, cv2.COLOR_GRAY2BGR)
        h1, w1 = image1.shape[:2]
        h2, w2 = image2.shape[:2]
        image1[round(h1 / 2), round(w1 / 2)] = (0, 0, 255)  # red dot for image 1
        image2[round(h2 / 2), round(w2 / 2)] = (255, 0, 0)  # blue dot for image 2

        stitcher = cv2.Stitcher.create(mode=1)
        (status, output) = stitcher.stitch([image1, image2])
        (status2, output2) = stitcher.stitch([image2, image1])

        if status != cv2.STITCHER_OK and status2 != cv2.STITCHER_OK:
            self.logger.info("Stitching failed")
            return
        else:
            self.logger.info(f"Stitching passed: {status == 0}, {status2 == 0}")

        self.stitched_image = output

        # Get the height and width of the image
        if output is not None:
            out_height, out_width = output.shape[:2]
            # Iterate through all pixels
            for y in range(out_height):
                for x in range(out_width):
                    b, g, r = output[y, x]

                    if r >= 200 and g <= 50 and b <= 50:
                        self.img1_center_xy = (x, out_height - y)
                    # Check if the pixel is blue
                    if r <= 50 and g <= 50 and b >= 200:
                        self.img2_center_xy = (x, out_height - y)

        if output2 is not None:
            out_height2, out_width2 = output2.shape[:2]
            for y in range(out_height2):
                for x in range(out_width2):
                    b, g, r = output2[y, x]
                    if r >= 200 and g <= 50 and b <= 50:
                        self.img1_center_xy = (x, out_height2 - y)
                    # Check if the pixel is blue
                    if r <= 50 and g <= 50 and b >= 200:
                        self.img2_center_xy = (x, out_height2 - y)

        if self.img1_center_xy is not None and self.img2_center_xy is not None:
            self.logger.info(
                f"Centers found: {self.img1_center_xy}, {self.img2_center_xy}"
            )
        else:
            self.logger.info(
                f"Centers not found: {self.img1_center_xy}, {self.img2_center_xy}"
            )

    def mouse_callback(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.target_centroid_xy = (x, y)


if __name__ == "__main__":
    # check argparse for --test flag
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--test", action="store_true", help="Run gamer gui without reading from serial"
    )
    parser.add_argument(
        "--local",
        action="store_true",
        help="Run gamer gui using local server instead of Digital ocean",
    )
    args = parser.parse_args()
    server_ip = "127.0.0.1" if args.local else "144.126.213.3"

    # set up serial process to read flight data from plane, and send drop commands/lat long to plane
    if args.test:
        # if we run in testing mode, we add flight data to redis directly (instead of reading over serial), but
        # still publish images over the server
        from ground_truth_data_emitter import publish_images_and_flight_data

        # check if ground_truth_dataset folder exists and has images
        data_path = Path(__file__).resolve().parent / "data" / "ground_truth_dataset"
        if not data_path.is_dir() or len(list(data_path.glob("*.JPG"))) == 0:
            print(
                f"No ground truth dataset found at {data_path}, please download all the images from\n"
                "https://drive.google.com/drive/folders/1rzYaf2xMA5ZJre6G3uIrMFc-7DKYdJcv?usp=drive_link\n"
                "to codex/gamer-gui/data/ground_truth_dataset/ and try again."
            )
            sys.exit(1)

        ground_truth_emitter = multiprocessing.Process(
            target=publish_images_and_flight_data, args=(server_ip,), daemon=True
        )
        ground_truth_emitter.start()
    else:
        # if not in testing mode, we need to read flight data via serial
        preset_port = "/dev/cu.usbserial-110"
        serial_ports = get_ports()
        serial_port = select_serial_port(serial_ports, preset_port=preset_port)
        baud_rate = 57600
        data_process = multiprocessing.Process(
            target=read_and_write_serial, args=(serial_port, baud_rate), daemon=True
        )
        data_process.start()

    # read images from the server, local or remote
    image_process = multiprocessing.Process(
        target=read_images, args=(args.local, 5557), daemon=True
    )
    image_process.start()

    # gamer gui in main process
    app = QApplication(sys.argv)
    set_text_colour(app, "black")
    # important: set app icon :)
    icon_path = Path(__file__).parent.resolve() / "assets" / "logo.png"
    icon_px = QPixmap(str(icon_path))
    app.setWindowIcon(icon_px)
    window = GamerGui()
    window.show()
    sys.exit(app.exec())
