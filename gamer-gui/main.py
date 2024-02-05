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

# local imports
from utils import gps, triangulation
import utils.plane_pub as plane_pub
from utils.image_helper import (
    cv_image_to_pixmap,
    annotate_centroid,
    get_centroid,
    get_hex_at_point,
    get_hsv_at_point,
)
import utils.redis_helper as redis_helper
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

        # window styling
        self.setWindowIcon(QtGui.QIcon("gamer-gui/assets/logo.png"))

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

        # read images from redis and put them in threadsafe queue
        img_read_thread = Thread(target=self.read_images_to_buffer, daemon=True)
        img_read_thread.start()

        process = multiprocessing.Process(
            target=read_images, args=("144.126.213.3", 5557)
        )
        process.start()

        # take them out at a slower rate and put them in the gallery
        gallery_filling_thread = Thread(
            target=self.read_images_from_buffer, daemon=True
        )
        gallery_filling_thread.start()
        self.showFullScreen()  # fullscreen
        self.showMaximized()  # fullscreen

        # self.plane_pub = plane_pub.ServerGroundToPlanePub() # if publishing to server
        self.plane_pub = plane_pub.SerialGroundToPlane(
            self.redis
        )  # if publishing to serial

        self.logger.info("GamerGUI initialized")

    def window_close(self):
        self.close()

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
        coordinates = list(self.angel.predict(frame))

        if len(coordinates) != 0:
            coordinates_tuple = coordinates[0]

        # the image might not be filling the image_area, so compensate by doing some math
        viewport_size = self.ui.image_area.size()
        image_size = frame.shape
        x_offset = (viewport_size.width() - image_size[1]) // 2
        y_offset = (viewport_size.height() - image_size[0]) // 2

        hsv = get_hsv_at_point(frame, x_offset, y_offset)

        if len(coordinates) != 0:
            self.xy = coordinates_tuple
            annotate_centroid(frame, self.xy, hsv, "centroid")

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

        # 2. get the angle of the centroid to the center to give to StagingImage
        image_center = (
            label.frame_medium.shape[1] // 2,
            label.frame_medium.shape[0] // 2,
        )
        # numpy arrays have lower numbers at the top in the y direction, we have to convert to cartesian coords
        image_height = label.frame_medium.shape[0]
        grid_converted_y = image_height - self.xy[1]
        grid_converted_x = self.xy[0]
        ydiff = grid_converted_y - image_center[1]
        xdiff = grid_converted_x - image_center[0]
        angle = degrees(atan2(ydiff, xdiff))
        self.logger.info(
            f"Centroid: ({grid_converted_x}, {grid_converted_y}),  image center: {image_center}, angle: {angle}"
        )

        # 3. get the hex code of the colour of the centroid to give to StagingImage
        hsv = get_hex_at_point(label.frame_medium, *self.xy)

        # make the staging image, supply it with the timestamp, angle, image and add it to the staging area
        new_label = StagingImage(picked_timestamp, angle, hsv)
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
        Gets the angle and timestamp of the two images in the staging area, fetches the flight data from Redis
        using the timestamp, and then runs the x algorithm and finally publishes to Redis. Should be replaced when
        GraphX is done.
        """
        if self.ui.staging_area.count() != 2:
            self.logger.info(
                "Wrong number of images in staging area to run the X algorithm"
            )
            return
        widget1: StagingImage = self.ui.staging_area.itemAt(0).widget()
        widget2: StagingImage = self.ui.staging_area.itemAt(1).widget()
        angle1, timestamp1 = widget1.angle, widget1.timestamp
        angle2, timestamp2 = widget2.angle, widget2.timestamp
        self.logger.debug(
            f"Angle, timestamp for images 1 and 2: {angle1}, {timestamp1}, {angle2}, {timestamp2}"
        )
        lat1, long1, bearing1 = self.redis.get_gps_data_from_timestamp(timestamp1)
        lat2, long2, bearing2 = self.redis.get_gps_data_from_timestamp(timestamp2)
        self.logger.debug(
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
        lat = intersect.lat
        long = intersect.lon
        target_name = f"g{self.predictions_sent_count}"
        self.logger.info(f"Prediction {target_name}: {intersect}")
        if not gps.gps_make_sense(lat, long):
            self.logger.warning(f"Intersect {intersect} is not sensible!")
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

    def __init__(self, timestamp, angle, colour):
        super().__init__()
        self.timestamp = timestamp
        self.angle = angle
        self.colour = colour


if __name__ == "__main__":
    # set up serial process to read flight data from plane, and send drop commands/lat long to plane
    preset_port = "/dev/cu.usbserial-110"
    serial_ports = get_ports()
    serial_port = select_serial_port(serial_ports, preset_port=preset_port)
    baud_rate = 57600
    process = multiprocessing.Process(
        target=read_and_write_serial, args=(serial_port, baud_rate)
    )
    process.start()

    # gamer gui in main process
    app = QApplication(sys.argv)
    set_text_colour(app, "black")
    window = GamerGui()
    window.show()
    sys.exit(app.exec())
