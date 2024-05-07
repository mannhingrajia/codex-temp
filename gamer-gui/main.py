"""
Main file for the Gamer GUI. This is the file that should be run to start the GUI.
Currently it is a mishmash of plane controls and the actual meat of the GraphX algorithm, allowing the user to
select the centroid of targets to send to some algorithm.
"""

# Python built-ins
import os
import copy
import datetime
import logging
import sys
from threading import Thread
from time import sleep
import json
from pathlib import Path
import multiprocessing
import ctypes
import platform
import argparse
from collections import deque
import requests

# Third-party libraries
import cv2
import numpy as np
from PySide6 import QtCore, QtWidgets, QtGui
from PySide6.QtCore import QObject, QEvent, Qt, QPoint
from PySide6.QtGui import QPalette, QColor, QPixmap
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QApplication,
)
import redis
from ubcaerodesign.networking import make_zmq_socket
from ubcaerodesign.logging_helper import get_logger

# local imports
import utils.plane_pub as plane_pub
from utils import gps
from utils.custom_qt_classes import QPlainTextEditLogger, GalleryImage, StagingImage
from utils.graphX import PixelGPS, calculate_unknown_gps_point
from utils.image_helper import (
    cv_image_to_pixmap,
    annotate_centroid,
    get_centroid,
    get_hex_at_point,
    get_hsv_at_point,
    image_to_base64,
)
import utils.redis_helper as redis_helper
from save_redis import save_redis_data


from ui_gamergui import Ui_MainWindow
from serial_radio import get_ports, select_serial_port, read_and_write_serial

from server_image_reader import read_images
from utils.cv_image_stitcher import OpenCVStitcher
from utils.custom_image_stitcher import CustomStitcher
from utils.skew_correction import perspective_correction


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
    static_lat = 34.175156
    static_long = -118.481376
    chosen_lat_long = None
    predictions_sent_count = 0
    center_predictions_sent_count = 0
    offset = None
    centroid_snapping = True
    picked_tl_label = None
    coords = None
    last_sent_data = None
    images_added_count = 0

    # doesn't exist unless on Windows
    if platform.system() == "Windows":
        myappid = "ubcaerodesigntaskbaricon"
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    def __init__(self, parent=None):
        """Initialize Gamer GUI"""
        super(GamerGui, self).__init__(parent=parent)
        self.setWindowFlag(Qt.FramelessWindowHint)  # deletes entire title bar

        self.showNormal()  # if we're fullscreen, popups from image stitching won't show properly
        self.showMaximized()  # fill screen, allow opencv popup

        self.is_paused = False  # for pausing the image queue stream
        self.was_paused = True  # state check for logging and stream pausing

        # angel, yolov9 model set-up
        # self.angel = Angel()
        # self.angel.setup()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.statusBar().hide()
        self.ui.gallery.setUniformItemSizes(True)  # free optimization for qlistwidgets

        self.logger = self.setup_logging()

        # set pixmaps
        self.ui.textlogo.setPixmap(QPixmap("gamer-gui/assets/textlogo.png"))
        self.ui.close_button.setIcon(QtGui.QIcon("gamer-gui/assets/close.png"))
        self.ui.minimize_button.setIcon(QtGui.QIcon("gamer-gui/assets/minimize.png"))

        # Connect signals to slots
        self.ui.close_button.clicked.connect(self.window_close)
        self.ui.minimize_button.clicked.connect(self.window_minimize)
        self.gallery_buffer = deque()
        self.images_signal.connect(self.update_gallery)

        self.setup_ui()

        # key press reaction setup
        self.eventFilter = GamerGuiKeyPressFilter(parent=self)
        self.installEventFilter(self.eventFilter)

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

        self.logger.info("Resetting gps stream and image queue in Redis")
        self.redis.clear_queue(
            "image_queue"
        )  # clearing queue because queue might have old data from old sessions
        # delete redis gps stream just in case there is xadd issues
        self.redis.xtrim("gps", minid="0", approximate=True)
        # make minnie publisher server
        try:
            self.minnie_pub = make_zmq_socket(
                "127.0.0.1", 6001, "gamer-gui-minnie", "connect", "pub"
            )
            self.logger.info("Connected to minnie")
        except Exception as e:
            self.logger.error(f"Could not connect to minnie: {e}")
        # read images from redis and put them in threadsafe queue
        # img_read_thread = Thread(target=self.read_images_to_buffer, daemon=True)
        # img_read_thread.start()

        # take them out at a slower rate and put them in the gallery
        gallery_filling_thread = Thread(
            target=self.read_images_from_buffer, daemon=True
        )
        gallery_filling_thread.start()

        # self.plane_pub = plane_pub.ServerGroundToPlanePub() # if publishing to server
        self.plane_pub = plane_pub.SerialGroundToPlane(
            self.redis
        )  # if publishing to serial

        self.logger.info("GamerGUI initialized")
        self.images_dir = Path(__file__).resolve().parent / "flight_data"
        # note, can't use colon in file name on windows
        date = datetime.datetime.now().strftime("%B %dth %Y %I,%M %p-images")
        self.images_dir = self.images_dir / date
        if not self.images_dir.exists():
            self.images_dir.mkdir(parents=True)
        self.logger.info(f"Saving images to {self.images_dir}")

    def mousePressEvent(self, event):
        """Allow dragging of the window by dragging on the title bar."""
        if event.buttons() == Qt.LeftButton and self.ui.textlogo.underMouse():
            self.offset = QPoint(event.position().x(), event.position().y())

    def mouseMoveEvent(self, event):
        """Combined with above, allows dragging."""
        # check if the mouse is under the qhboxlayout called titlebar_area
        if (
            event.buttons() == Qt.LeftButton
            and self.ui.textlogo.underMouse()
            and self.offset is not None
        ):
            self.move(
                self.pos()
                + QPoint(event.scenePosition().x(), event.scenePosition().y())
                - self.offset
            )

    def setup_ui(self):
        """Setup UI to have correct event listeners, button clicks, options etc."""
        # react to mouse clicks on the main area
        self.ui.image_area.setMouseTracking(True)
        self.ui.image_area.mousePressEvent = self.image_area_click_event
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
            self.plane_send_target_drop
        )  # we are not arming at comp, just force drop
        self.ui.manual_load_button.clicked.connect(self.manual_load_lat_long)
        self.ui.force_drop_slider.setMaximum(100)
        self.ui.force_drop_slider.valueChanged.connect(self.check_force_drop)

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

        log_file = logs_dir / (
            datetime.datetime.now().strftime("%m-%d-%Y, %H_%M_%S") + ".log"
        )

        # initialize logging to log to log file, stdout, and the log area of ui
        # logging_config(log_stream, log_file=None, log_level=logging.INFO, add_handler=None)
        logger = get_logger(
            sys.stderr,
            log_file,
            extra_handlers=[QPlainTextEditLogger(self.ui.logging_scroll_container)],
        )

        return logger

    # the principal functions below are laid out somewhat in the order in which images go through Gamer GUI

    def read_images_from_buffer(self):
        """
        Continuously reads images from the Redis queue, adjusting processing based on the application's state.
        It processes a larger batch upon resuming to catch up with the high rate of incoming images.
        """
        while True:
            if self.is_paused:
                self.was_paused = True  # status for pause to handle a larger batch when resuming after pause
                sleep(1)
                continue

            try:
                queue_length = self.redis.llen("image_queue")
                if self.was_paused:
                    # Determine a dynamic batch size based on queue length after pausing
                    batch_size = min(
                        max(30, queue_length // 10), 90
                    )  # Ddjust batch size dynamically based on queue size
                    self.was_paused = False
                else:
                    batch_size = 30  # Standard batch size, assuming 30 fps

                for _ in range(batch_size):
                    image_data = self.redis.dequeue_image(
                        "image_queue"
                    )  # adjusted to use the new queue method since no pubsub
                    if image_data:
                        image = np.asarray(image_data["image"], dtype=np.uint8)
                        frame = cv2.imdecode(image, -1)
                        timestamp = image_data["time"]

                        self.timestamp = timestamp
                        self.frame = frame
                        self.images_signal.emit()

            except Exception as e:
                self.logger.error(f"Error fetching images from Redis: {e}")

    @QtCore.Slot()
    def update_gallery(self):
        """
        Updates the gallery by dynamically releasing images from the redis queue into the UI.
        Amount released depends on how big the queue is.
        """
        if self.frame is None:
            return

        self.images_added_count += 1

        # medium frame is for stitching and image area,
        # small frame is for gallery and staging area
        frame_medium = cv2.resize(self.frame, dsize=(800, 450))
        frame_medium = cv2.cvtColor(frame_medium, cv2.COLOR_BGR2RGB)

        if self.images_added_count % 2 == 0:
            # save image to self.image
            cv2.imwrite(
                f"{self.images_dir}/{self.images_added_count}.jpg", frame_medium
            )

        frame_small = cv2.resize(frame_medium, dsize=(192, 108))

        new_label = GalleryImage(self.timestamp, frame_medium, frame_small)
        image = cv_image_to_pixmap(frame_small)
        new_label.setPixmap(image)
        new_label.setMargin(5)

        self.gallery_buffer.append(new_label)
        # If not paused, release images one by one; otherwise, check for batch release post-pause
        if not self.is_paused:
            self.release_image_from_buffer()
        elif (
            len(self.gallery_buffer) >= 90
        ):  # Example threshold for a significant catch-up
            for _ in range(
                min(len(self.gallery_buffer), 30)
            ):  # Example batch size for release
                self.release_image_from_buffer()

    def release_image_from_buffer(self):
        """
        Helper function to move an image from the buffer to the UI gallery.
        """
        if not self.gallery_buffer:
            return

        new_label = self.gallery_buffer.popleft()
        list_widget_item = QtWidgets.QListWidgetItem()
        list_widget_item.setSizeHint(new_label.sizeHint())
        self.ui.gallery.addItem(list_widget_item)
        self.ui.gallery.setItemWidget(list_widget_item, new_label)

    def gallery_clicked(self, item: QtWidgets.QListWidgetItem):
        """When a gallery image is clicked, show the image in the main image area"""
        label: GalleryImage = self.ui.gallery.itemWidget(item)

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

    def image_area_click_event(self, event):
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

        self.flight_path = self.redis.get_gps_data_between_timestamps(
            timestamp1, timestamp2
        )

        self.logger.info(
            f"Lat, long for images 1 and 2: {lat1}, {long1}, {lat2}, {long2}"
        )
        if lat1 is None or lat2 is None:
            self.logger.warning(
                "No GPS data found for one or both of the timestamps, can't run the X algorithm"
            )
            return
        # stitch images together, calculate gps coordinates of points, save to redis, send to minnie for verification

        coords = dict(lat1=lat1, long1=long1, lat2=lat2, long2=long2)
        self.coords = coords
        self.frame1 = frame1
        self.frame2 = frame2
        self.run_cv_image_stitcher()

    def run_cv_image_stitcher(self):
        """Run cv image stitcher. If it fails, run custom stitcher. Since it makes a pyqt window to let us select a
        centroid, give it a way to start the custom stitcher if it fails (panic_callback).
        """
        # fmt: off
        img_stitcher = OpenCVStitcher(self.frame1, self.frame2, self.logger, callback=self.stitcher_result_handler,
                                      panic_run_custom=self.run_custom_image_stitcher)
        # fmt: on
        try:
            centroid_selector = img_stitcher.stitch()
        except Exception as e:
            self.logger.error(
                f"Unexpected stitcher fail: {e}, running custom stitcher in case"
            )
            self.run_custom_image_stitcher()
            return
        if centroid_selector is not None:
            centroid_selector.show()
            # keep a reference to the stitcher so it doesn't get garbage collected
            self._centroid_selector = centroid_selector

    def run_custom_image_stitcher(self):
        # launch pyqt stitcher, pass it callback to call when done
        stitcher = CustomStitcher(
            self.frame1, self.frame2, callback=self.stitcher_result_handler
        )
        stitcher.show()
        self._stitcher = stitcher  # keep a reference to the stitcher so it doesn't get garbage collected

    def stitcher_result_handler(
        self,
        stitched_image: np.array,
        img_1_center: tuple[int, int],
        img_2_center: tuple[int, int],
        centroid_center: tuple[int, int],
    ):
        reference_point1 = PixelGPS(
            xy=img_1_center, lat=self.coords["lat1"], long=self.coords["long1"]
        )
        reference_point2 = PixelGPS(
            xy=img_2_center, lat=self.coords["lat2"], long=self.coords["long2"]
        )
        unknown_point = PixelGPS(xy=centroid_center)

        pred_lat, pred_long = calculate_unknown_gps_point(
            reference_point1, reference_point2, unknown_point
        )
        target_name = f"G{self.predictions_sent_count}"
        self.logger.info(f"Prediction {target_name}: {[pred_lat, pred_long]}")
        pred_lat, pred_long = gps.lat_long_to_degrees_not_e7(pred_lat, pred_long)
        prediction_dict = {
            "lat": pred_lat,
            "long": pred_long,
            "name": target_name,
        }
        self.redis.publish("target_prediction", json.dumps(prediction_dict))
        self.redis.hset("target_prediction", target_name, json.dumps(prediction_dict))

        # convert to PIL image
        base64_image, width, height = image_to_base64(stitched_image)

        top_left = PixelGPS(xy=[0, height])
        bottom_left = PixelGPS(xy=[0, 0])
        top_right = PixelGPS(xy=[width, height])
        top_left.lat, top_left.long = calculate_unknown_gps_point(
            reference_point1, reference_point2, top_left
        )
        bottom_left.lat, bottom_left.long = calculate_unknown_gps_point(
            reference_point1, reference_point2, bottom_left
        )
        top_right.lat, top_right.long = calculate_unknown_gps_point(
            reference_point1, reference_point2, top_right
        )

        data = {
            "top_left_gps_lat": top_left.lat,
            "top_left_gps_long": top_left.long,
            "bottom_left_gps_lat": bottom_left.lat,
            "bottom_left_gps_long": bottom_left.long,
            "top_right_gps_lat": top_right.lat,
            "top_right_gps_long": top_right.long,
            "predict_gps_lat": pred_lat,
            "predict_gps_long": pred_long,
            "composite_image": base64_image,
            "predict_count": self.predictions_sent_count,
            "path": self.flight_path,
        }

        self.last_sent_data = data
        self.minnie_pub.send_json(data)
        self.logger.info("Sent data to minnie")
        self.coords = None
        self.flight_path = None
        self.predictions_sent_count += 1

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
        lat, long = gps.lat_long_to_degrees_not_e7(self.static_lat, self.static_long)
        self.set_lat_long(lat, long, "Static")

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
        # return
        lat, long = gps.lat_long_to_degrees_not_e7(lat, long)
        self.set_lat_long(lat, long, "Prediction")

    def send_message_to_webhook(self, webhook_url, message):
        data = {"content": message}
        response = requests.post(webhook_url, json=data)
        if response.status_code == 204:
            print("Message sent successfully to the webhook.")
        else:
            print("Failed to send message to the webhook.")

    def plane_send_target_drop(self):
        """
        Sends plane drop coordinates. Possibly arms the plane, possibly drops it right away, should decide later.
        """
        if self.chosen_lat_long is None:
            self.logger.info("No lat long chosen, can't send!")
            return
        self.logger.info(f"Requesting target drop at {self.chosen_lat_long}")
        self.send_message_to_webhook(
            "https://discord.com/api/webhooks/1226017923475443733/MAlMI8QUkjeS2_EegaPB1rYkbyzKdq9vaJwQv57YIo3FMOMYp3T1b3nhSKHuk2VEGg4I",
            f"{self.chosen_lat_long}",
        )

        self.plane_pub.set_target(self.chosen_lat_long[0], self.chosen_lat_long[1])

    def manual_load_lat_long(self):
        """
        Manually typing in lat and long in an emergency.
        """
        lat = self.ui.lat_line_edit.text()
        long = self.ui.long_line_edit.text()
        if lat in [None, "", "0"] or long in [None, "", "0"]:
            self.logger.info("Invalid lat long!")
            return
        try:
            lat = float(lat)
            long = float(long)
        except ValueError:
            self.logger.info("Can't convert lat long to float!")
            return
            # return
        lat, long = gps.lat_long_to_degrees_e7(lat, long)
        self.set_lat_long(lat, long, "Manual")

    def set_lat_long(self, lat, long, source: str):
        """Set the current lat long of the app."""
        self.chosen_lat_long = (lat, long)

        self.ui.lat_line_edit.setText(str(self.chosen_lat_long[0]))
        self.ui.long_line_edit.setText(str(self.chosen_lat_long[1]))

        self.logger.info(f"{source} lat long set to {self.chosen_lat_long}")

    def resend_minnie_data(self):
        if self.last_sent_data is None:
            self.logger.warning("No data to resend!")
            return
        self.minnie_pub.send_json(self.last_sent_data)
        self.logger.info("Resent data to minnie")

    def closeEvent(self, event):
        # run when gamer gui is closed or x'd
        self.redis.clear_queue("image_queue")
        save_redis_data()
        self.logger.info("Saved Redis Data")
        super().closeEvent(event)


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
                    if widget.isMaximized():
                        widget.showNormal()
                    else:
                        widget.showMaximized()
            if text == "p":
                # Toggle the is_paused state
                widget.is_paused = not widget.is_paused
                widget.logger.info(
                    f"Image stream {'paused' if widget.is_paused else 'resumed'}."
                )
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
            elif text == "r":
                widget.resend_minnie_data()
        return False


def set_text_colour(app: QApplication, colour: str):
    palette = app.palette()
    text_color = QColor(colour)
    palette.setColor(QPalette.Text, text_color)
    palette.setColor(QPalette.ButtonText, text_color)
    palette.setColor(QPalette.WindowText, text_color)
    app.setPalette(palette)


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
        preset_port = "/dev/cu.usbserial-AQ01NRV5"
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
