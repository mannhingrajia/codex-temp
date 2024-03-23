"""
Manual image stitcher that allows rotation, scale and translation of image2 over image1, made with PyQT

Controls:
- Nothing held: translate image 2
- R + drag mouse: rotate image 2
- S + drag mouse: scale image 2
- 1: set image 1 center
- 2: set image 2 center
- 3: set centroid center
- Enter: take screenshot of the composite image and send back to gamer gui, once all centers clicked

"""

import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsPixmapItem,
    QLabel,
    QGraphicsEllipseItem,
)
from PySide6.QtGui import QPixmap, QImage, QTransform
from PySide6.QtCore import Qt, Slot, QPointF, QPoint
from pathlib import Path
import cv2
import numpy as np
from enum import Enum


class ModeEnum(str, Enum):
    """Enum for states of the manual stitcher app."""

    TRANSLATE = "translate"
    ROTATE = "rotate"
    SCALE = "scale"
    IM1 = "im1"
    IM2 = "im2"
    CENTROID = "centroid"


class CustomGraphicsObject(QGraphicsPixmapItem):
    """
    Custom QGraphicsPixmapItem that allows rotation, scale and translation of the overlay image by
    mouse drag + key press. Also allows setting the center of the image by clicking on it.

    Made this for image 2 mostly, since that is being transformed, but in order to be able to click the centers
    on image1, I made this class flexible (movable=False for image1, movable=True for image2).
    """

    def __init__(self, pixmap, parent, movable=True):
        super().__init__(pixmap)
        if movable:
            self.setAcceptHoverEvents(True)
            self.setFlag(QGraphicsPixmapItem.ItemIsMovable, True)
            self.setFlag(QGraphicsPixmapItem.ItemIsSelectable, True)
            self.setFlag(QGraphicsPixmapItem.ItemSendsGeometryChanges, True)
            self.setOpacity(0.5)
            # set transform origin point
            self.setTransformOriginPoint(self.boundingRect().center())
        self.mode = "translate"
        self.movable = movable
        self.parent = parent

    def mousePressEvent(self, event):
        """On click, set the start position of a drag, and if we're labelling centers, update the main window."""
        self.last_pos = event.pos()  # for dragging

        # for labelling centers
        curr_pos_cart = (
            int(event.scenePos().x()),
            int(self.parent.view.height() - event.scenePos().y()),
        )  # cartesian for graphx
        if self.mode in [ModeEnum.IM1, ModeEnum.IM2, ModeEnum.CENTROID]:
            # draw an ellipse at the event position
            ellipse = QGraphicsEllipseItem(
                event.scenePos().x() - 5, event.scenePos().y() - 5, 10, 10
            )
            ellipse.setBrush(Qt.darkMagenta)
            self.parent.scene.addItem(ellipse)
        if self.mode == ModeEnum.IM1:
            self.parent.im1_center = curr_pos_cart
            self.parent.update_info_label()
        elif self.mode == ModeEnum.IM2:
            self.parent.im2_center = curr_pos_cart
            self.parent.update_info_label()
        elif self.mode == ModeEnum.CENTROID:
            self.parent.centroid_center = curr_pos_cart
            self.parent.update_info_label()

    def mouseMoveEvent(self, event):
        """
        If mouse moves, it's a drag. Rotate/scale/move if it's a movable image, and
        update the centers if labelling centers (user might click and drag when labelling centers).
        """
        delta = event.pos() - self.last_pos
        if self.movable:
            # only try moving options if it's a movable image, i.e. image 2
            if event.buttons() & Qt.LeftButton:
                # if r key, rotate
                if self.mode == ModeEnum.ROTATE:
                    self.rotate_image(delta.y() + delta.x())
                    self.parent.rotation = self.rotation()
                    self.parent.update_info_label()
                elif self.mode == ModeEnum.SCALE:
                    self.scale_image(delta.y())
                    self.parent.scale = self.scale()
                    self.parent.update_info_label()
                elif self.mode == ModeEnum.TRANSLATE:
                    self.moveBy(delta.x(), delta.y())

        curr_pos_cart = (
            int(event.scenePos().x()),
            int(self.parent.view.height() - event.scenePos().y()),
        )  # cartesian for graphx
        if self.mode in [ModeEnum.IM1, ModeEnum.IM2, ModeEnum.CENTROID]:
            # draw an ellipse at the event position while holding
            ellipse = QGraphicsEllipseItem(
                event.scenePos().x() - 5, event.scenePos().y() - 5, 10, 10
            )
            ellipse.setBrush(Qt.darkMagenta)
            self.parent.scene.addItem(ellipse)
        if self.mode == ModeEnum.IM1:
            self.parent.im1_center = curr_pos_cart
            self.parent.update_info_label()
        elif self.mode == ModeEnum.IM2:
            self.parent.im2_center = curr_pos_cart
            self.parent.update_info_label()
        elif self.mode == ModeEnum.CENTROID:
            self.parent.centroid_center = curr_pos_cart
            self.parent.update_info_label()

    def mouseReleaseEvent(self, event):
        """
        When we release the mouse, remove the circles we drew when labelling centers.
        """
        if self.mode in [ModeEnum.IM1, ModeEnum.IM2, ModeEnum.CENTROID]:
            for item in self.parent.scene.items():
                if isinstance(item, QGraphicsEllipseItem):
                    self.parent.scene.removeItem(item)

    def rotate_image(self, delta_y):
        rotation_angle = self.rotation() + delta_y / 500.0  # calibrated
        self.setRotation(rotation_angle)

    def scale_image(self, delta_y):
        scale_factor = (
            1.0 - delta_y / 1000.0  # calibrated
        )  # need minus sign to increase scale when mouse goes up
        self.setScale(scale_factor)


def crop_black_out(image):
    """Crops black part out of composite image."""
    height, width, _ = image.shape
    # crop the image to the highest line that is all black
    # find the last line that is all black
    black_region = image[
        : height // 2 - 1, 10 : width - 10, :
    ]  # padding on sides to avoid gray side edges, also
    # search above the middle line because the boundary between images is black
    black_mask = np.all(black_region == [0, 0, 0, 255], axis=2)
    summed = np.sum(black_mask, axis=1)
    # reverse so argmax finds the last line, otherwise there are ties and it takes the first line
    summed = summed[::-1]
    last_black_line = (
        height // 2 - 1 - np.argmax(summed)
    )  # subtract from middle to account for reversal we just did
    return image[last_black_line:, :, :]


class CustomStitcher(QMainWindow):
    """Custom image stitcher that allows rotation, scale and translation of the image 2, and labelling of centers."""

    def __init__(self, img_1: np.array, img_2: np.array, callback=None):
        """
        Make custom stitcher object. Calls callback at the end when composite image is made and centers are labelled.
        Assumes the images are in RGB format.
        """
        super().__init__()
        # add red circle to img 1 center,  blue circle to img 2 center for easier labelling later
        # fmt: off
        cv2.circle(img_1, (int(img_1.shape[1] / 2), int(img_1.shape[0] / 2)), img_1.shape[1] // 70,
            (0, 0, 255), -1)
        cv2.circle(img_2, (int(img_2.shape[1] / 2), int(img_2.shape[0] / 2)), img_2.shape[1] // 70,
            (255, 0, 0), -1)
        q_img_1 = QImage(img_1, img_1.shape[1], img_1.shape[0], img_1.strides[0], QImage.Format_RGB888)
        q_img_2 = QImage(img_2, img_2.shape[1], img_2.shape[0], img_2.strides[0], QImage.Format_RGB888)
        # fmt: on

        # Convert to pixmap
        pixmap_1 = QPixmap(q_img_1)
        pixmap_2 = QPixmap(q_img_2)
        # resize to width = 800, experimentally determined
        pixmap_1 = pixmap_1.scaledToWidth(800)
        pixmap_2 = pixmap_2.scaledToWidth(800)

        # Create graphics view and scene for images
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        self.view.setMouseTracking(True)
        self.view.mousePressEvent = self.view.mousePressEvent
        self.view.mouseMoveEvent = self.view.mouseMoveEvent
        self.setCentralWidget(self.view)
        # set background to purple
        self.scene.setBackgroundBrush(Qt.black)

        # Add image items to the scene
        self.item_1: CustomGraphicsObject = CustomGraphicsObject(
            pixmap_1, parent=self, movable=False
        )
        self.scene.addItem(self.item_1)
        self.item_1.setPos(0, pixmap_1.height())  # image 1 at bottom

        self.item_2: CustomGraphicsObject = CustomGraphicsObject(pixmap_2, parent=self)
        self.scene.addItem(self.item_2)
        self.item_2.setPos(0, 0)  # image 2 at top

        # Set window title
        self.setWindowTitle("Composite image stitcher. Controls: R, S, 1, 2, 3, Enter")
        # make window twice the height of one of the images
        self.resize(pixmap_1.width(), pixmap_1.height() * 2)

        # Create QLineEdit widget to show the state of the app
        self.rotation = 0
        self.scale = 1
        self.im1_center = None
        self.im2_center = None
        self.centroid_center = None
        self.info_label = QLabel(self)
        self.info_label.setGeometry(
            30, 0, 800, 30
        )  # put it near the top because we drag image 2 down
        # set text to white
        self.info_label.setStyleSheet("color: white")
        self.update_info_label()
        self.info_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.callback = callback

    def update_info_label(self):
        """Update the info label with the current state of the app."""
        self.info_label.setText(
            f"Mode: {self.item_2.mode} Scale (s): {self.scale:.2f}, Rotation (r): {self.rotation:.2f}, im1 (1): "
            f"{self.im1_center}, im (2): {self.im2_center}, centroid (3): {self.centroid_center}"
        )

    def keyPressEvent(self, event):
        """
        React to top-level key presses to change the mode of the app. Behaviour in CustomGraphicsObject changes when
        the mode changes. Maybe mode could be the parent's attribute, but whatever.

        Also react to enter key, which triggers the completion of the app.
        """
        # for R, S, 1, 2, 3 keys, change the mode of the app. Only image 2 needs to know about transformation modes
        # image 2 can just know about 1, 2, 3 for choosing the centers
        if event.key() == Qt.Key_R:
            self.item_2.mode = ModeEnum.ROTATE
        elif event.key() == Qt.Key_S:
            self.item_2.mode = ModeEnum.SCALE
        elif event.key() == Qt.Key_1:
            self.item_1.mode = ModeEnum.IM1
            self.item_2.mode = ModeEnum.IM1
        elif event.key() == Qt.Key_2:
            self.item_1.mode = ModeEnum.IM2
            self.item_2.mode = ModeEnum.IM2
        elif event.key() == Qt.Key_3:
            self.item_1.mode = ModeEnum.CENTROID
            self.item_2.mode = ModeEnum.CENTROID
        # for enter key, if we have everything, send the result (composite image, image centers, centroid location)
        # back to gamer gui
        elif event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            self.finish()
        # update info label to reflect current state
        self.update_info_label()

    def keyReleaseEvent(self, event):
        """If we release a key, go back to the default translate mode"""
        self.item_2.mode = ModeEnum.TRANSLATE
        self.update_info_label()

    def finish(self):
        """Take a screenshot of the composite image and send it back to gamer gui with the centers."""
        if not self.im1_center or not self.im2_center or not self.centroid_center:
            print("Need to set all the centers first!")
            return
        # hide the info_label before taking a screenshot
        self.info_label.hide()
        # wait a bit?
        QApplication.processEvents()
        screenshot = QApplication.primaryScreen().grabWindow(self.winId())
        # Convert the screenshot to a format compatible with OpenCV
        image = screenshot.toImage().convertToFormat(
            QImage.Format.Format_RGBA8888
        )  # 4 corresponds to RGBA format
        # convert to size of image 1 width and image 1 height * 2, otherwise it would be the size of the screenshot
        image = image.scaled(
            self.item_1.pixmap().width(), self.item_1.pixmap().height() * 2
        )
        width = image.width()
        height = image.height()
        ptr = image.bits()
        # Create a numpy array from the image data
        np_image = bytearray(ptr)
        cv_image = np.array(np_image).reshape(height, width, 4)
        cv_image = crop_black_out(cv_image)
        # Convert the image from RGBA to BGR (OpenCV format)
        cv_image_bgr = cv2.cvtColor(cv_image, cv2.COLOR_RGBA2BGRA)
        # Display the captured image using OpenCV
        self.callback(
            cv_image_bgr, self.im1_center, self.im2_center, self.centroid_center
        )
        self.info_label.show()
        self.close()


if __name__ == "__main__":

    def dummy_callback(*args):
        print("Callback called with args:", args)

    app = QApplication(sys.argv)
    # Paths to the images
    data_path = Path(__file__).resolve().parent.parent / "data" / "ground_truth_dataset"

    img_1 = str(data_path / "DJI_0108.JPG")
    img_2 = str(data_path / "DJI_0119.JPG")
    img_1 = cv2.imread(img_1)
    img_2 = cv2.imread(img_2)
    img_1 = cv2.cvtColor(img_1, cv2.COLOR_BGR2RGB)
    img_2 = cv2.cvtColor(img_2, cv2.COLOR_BGR2RGB)
    window = CustomStitcher(img_1, img_2, dummy_callback)
    window.show()
    sys.exit(app.exec())
