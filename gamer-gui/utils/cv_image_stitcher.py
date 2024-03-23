"""
Cv2 stitcher for making a composite image.

Converts image to grayscale, adds coloured dots to the center of the image, and then uses OpenCV's stitcher to
create a composite image. If the stitch is successful and the dots are found, the composite image is displayed
in a PyQT window for the user to click on the centroid of the target. If at any point the stitch fails, or the user
presses esc on the PyQT window because the centers look wrong, the custom_image_stitcher is ran instead
via Gamer Gui.
"""

import cv2
import numpy as np

import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QLabel,
    QGraphicsScene,
    QGraphicsView,
    QGraphicsPixmapItem,
    QGraphicsEllipseItem,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QImage


def bluest_or_reddest_pixel(image: np.array, blue=True):
    """Return index of bluest or reddest pixel."""
    out_height, out_width = image.shape[:2]
    if blue:
        mask = (image[:, :, 2] <= 50) & (image[:, :, 1] <= 50) & (image[:, :, 0] >= 200)
    else:
        mask = (image[:, :, 2] >= 200) & (image[:, :, 1] <= 50) & (image[:, :, 0] <= 50)
    if not np.any(mask):
        # no pixels found
        return None
    pixel = np.unravel_index(np.argmax(image[:, :, 0] * mask), (out_height, out_width))
    return pixel


class OpenCVStitcher:
    """
    Class to stitch two images together and find the centers of the images after stitching.

    Tries using OpenCV's stitcher at first, and then a pyqt window to get the centroid of the target from the user.
    If we fail at any point, calls the custom stitcher.
    Centers are returned with the origin at the bottom-left corner of the image, cartesian style.
    """

    def __init__(self, img1, img2, logger, callback, panic_run_custom):
        """Initialize stitcher."""
        self.logger = logger
        self.img1 = img1
        self.img2 = img2
        self.target_centroid_xy = None
        self.callback = callback
        self.panic_run_custom = panic_run_custom

    def stitch(self):
        """
        Stitch together two images using OpenCV, find the centers of the two images after stitching, and find
        the center of the target after using an opencv popup.
        """
        image1 = self.img1.copy()
        image2 = self.img2.copy()
        img1_center_xy = None
        img2_center_xy = None
        # convert to grayscale and add coloured dots so we can find them after stitching
        image1_gray = cv2.cvtColor(image1, cv2.COLOR_BGR2GRAY)
        image2_gray = cv2.cvtColor(image2, cv2.COLOR_BGR2GRAY)
        # back to colour so we can add coloured dots
        image1 = cv2.cvtColor(image1_gray, cv2.COLOR_GRAY2BGR)
        image2 = cv2.cvtColor(image2_gray, cv2.COLOR_GRAY2BGR)
        h1, w1 = image1.shape[:2]
        h2, w2 = image2.shape[:2]

        # fmt off
        image1[round(h1 / 2), round(w1 / 2)] = (0, 0, 255)  # red dot for image 1
        image1[round(h1 / 2) + 1, round(w1 / 2)] = (0, 0, 255)  # red dot for image 1
        image2[round(h2 / 2), round(w2 / 2)] = (255, 0, 0)  # blue dot for image 2
        image2[round(h2 / 2) + 1, round(w2 / 2)] = (255, 0, 0)  # blue dot for image 2
        # fmt on

        stitcher = cv2.Stitcher.create(mode=1)  # mode 1 for no warping
        # try stitching both ways in case a center is covered by the other image
        (status, output) = stitcher.stitch([image1, image2])  # image 2 covers img 1
        (status2, output2) = stitcher.stitch([image2, image1])  # image 1 covers img 2

        if status != cv2.STITCHER_OK and status2 != cv2.STITCHER_OK:
            self.logger.info("Stitching failed for both combinations of images")
            self.panic_run_custom()
            return None

        else:
            self.logger.info(f"Stitching passed: {status == 0}, {status2 == 0}")

        # might be redundant? Chesterton's fence though idk
        if output is None and output2 is None:
            self.logger.info("No output image was made, stitching failed")
            self.panic_run_custom()
            return None
        # track reddest and bluest pixels to see if they were wrong when stitcher fails to find centers
        # Get the height and width of the image
        if output is not None:
            img2_center_xy = bluest_or_reddest_pixel(output, blue=True)
            img1_center_xy = bluest_or_reddest_pixel(output, blue=False)
        if output2 is not None:
            if img2_center_xy is None:
                img2_center_xy = bluest_or_reddest_pixel(output2, blue=True)
            if img1_center_xy is None:
                img1_center_xy = bluest_or_reddest_pixel(output2, blue=False)

        if img1_center_xy is not None and img2_center_xy is not None:
            # flip the x and y because numpy
            img1_center_xy = (img1_center_xy[1], img1_center_xy[0])
            img2_center_xy = (img2_center_xy[1], img2_center_xy[0])
            self.logger.info(f"Centers found: {img1_center_xy}, {img2_center_xy}")
        else:
            # if they're not automatically found, panic
            self.logger.info(f"Centers not found: {img1_center_xy}, {img2_center_xy}")
            self.panic_run_custom()
            return None

        output_image = output if output is not None else output2
        # Display the image with the dot
        image_to_display = output_image.copy()
        # add the centers to output_image for sanity check
        image_to_display = cv2.circle(
            image_to_display, img1_center_xy, 5, (0, 0, 255), -1
        )
        image_to_display = cv2.circle(
            image_to_display, img2_center_xy, 5, (255, 0, 0), -1
        )

        # change img1_center_xy and img2_center_xy to be cartesian
        img1_center_xy = (img1_center_xy[0], output_image.shape[0] - img1_center_xy[1])
        img2_center_xy = (img2_center_xy[0], output_image.shape[0] - img2_center_xy[1])
        # open pyqt ui to get centroid of target
        window = PyQTCentroidUI(
            image_to_display,
            img1_center_xy,
            img2_center_xy,
            self.callback,
            self.panic_run_custom,
        )
        window.show()
        return window  # return the window so it doesn't leave scope and get garbage collected


class ClickablePixmapItem(QGraphicsPixmapItem):
    """
    Object to contain an image and react to key presses.
    Basically a CustomGraphicsObject from custom_image_stitcher but with no transformation controls.
    """

    def __init__(self, pixmap, parent=None):
        super().__init__(pixmap)
        # unsure if any of these flags are necessary lmao
        self.setAcceptHoverEvents(True)
        self.setFlag(QGraphicsPixmapItem.ItemIsSelectable, True)
        self.setFlag(QGraphicsPixmapItem.ItemSendsGeometryChanges, True)
        self.setFlag(QGraphicsPixmapItem.ItemIsFocusable, True)
        self.parent = parent

    def mousePressEvent(self, event):
        """On click, set centroid position and show with an ellipse."""
        curr_pos_cart = (
            int(event.scenePos().x()),
            int(self.parent.view.height() - event.scenePos().y()),
        )  # cartesian for graphx
        # draw an ellipse at the event position
        ellipse = QGraphicsEllipseItem(
            event.scenePos().x() - 5, event.scenePos().y() - 5, 10, 10
        )
        ellipse.setBrush(Qt.darkMagenta)
        self.parent.scene.addItem(ellipse)
        self.parent.centroid_center = curr_pos_cart
        self.parent.update_info_label()

    def mouseMoveEvent(self, event):
        """
        Same as mousePress but in case the user drags.
        """
        curr_pos_cart = (
            int(event.scenePos().x()),
            int(self.parent.view.height() - event.scenePos().y()),
        )  # cartesian for graphx
        ellipse = QGraphicsEllipseItem(
            event.scenePos().x() - 5, event.scenePos().y() - 5, 10, 10
        )
        ellipse.setBrush(Qt.darkMagenta)
        self.parent.scene.addItem(ellipse)
        self.parent.centroid_center = curr_pos_cart
        self.parent.update_info_label()

    def mouseReleaseEvent(self, event):
        """
        When we release the mouse, remove the circles we drew when labelling the centroid.
        """
        for item in self.parent.scene.items():
            if isinstance(item, QGraphicsEllipseItem):
                self.parent.scene.removeItem(item)


class PyQTCentroidUI(QMainWindow):
    """Class to open a PyQT window to get the centroid of the target from the user. Uses ClickablePixmapItem"""

    def __init__(
        self,
        composite_image: np.array,
        img1_center_xy,
        img2_center_xy,
        callback,
        panic_callback,
    ):
        super().__init__()
        # add red circle to img 1 center,  blue circle to img 2 center for easier labelling later
        # fmt: off
        height, width = composite_image.shape[:2]
        q_img = QImage(composite_image, width, height, composite_image.strides[0], QImage.Format_BGR888)
        # fmt: on

        # Convert to pixmap
        pixmap = QPixmap(q_img)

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
        self.item_1 = ClickablePixmapItem(pixmap, parent=self)
        self.scene.addItem(self.item_1)
        self.item_1.setPos(0, 0)  # image 1 at bottom
        # Set window title
        self.setWindowTitle(
            "Click on the centroid and then enter, or esc if centers are bad"
        )
        # make window twice the height of one of the images
        self.resize(pixmap.width(), pixmap.height())

        # Create QLineEdit widget to show the state of the app
        self.rotation = 0
        self.scale = 1
        self.composite_image = composite_image
        self.centroid_center = None
        self.im_1_center = img1_center_xy
        self.im_2_center = img2_center_xy
        self.info_label = QLabel(self)
        self.info_label.setGeometry(
            30, 0, 800, 30
        )  # put it near the top because we drag image 2 down
        # set text to white
        self.info_label.setStyleSheet("color: white")
        self.update_info_label()
        self.info_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.callback = callback
        self.panic_button = panic_callback

    def update_info_label(self):
        """Update the info label with the current state of the app (centroid)."""
        self.info_label.setText(
            f"im1_center: {self.im_1_center}, im2_center: {self.im_2_center}, centroid: {self.centroid_center}"
        )

    def keyPressEvent(self, event):
        """Enter to finish, escape to cancel if the centers are bad, and to start the custom stitcher"""

        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            self.finish()
        elif event.key() == Qt.Key_Escape:
            """Centers look bad. Panic!"""
            self.panic_button()
            self.close()

        # update info label to reflect current state
        self.update_info_label()

    def finish(self):
        """Report centroid back to gamer gui with centers and image gained from cv2 stitcher"""
        if not self.centroid_center:
            print("Need to set the centroid first!")
            return

        self.callback(
            self.composite_image,
            self.im_1_center,
            self.im_2_center,
            self.centroid_center,
        )
        self.close()


if __name__ == "__main__":
    # untested
    from pathlib import Path

    data_path = Path(__file__).resolve().parent / "data" / "ground_truth_dataset"
    img1 = cv2.imread(str(data_path / "DJI_0130.JPG"))
    img1_centroid = (2140, 171)
    img2 = cv2.imread(str(data_path / "DJI_0141.JPG"))
    img2_centroid = (2134, 1901)
    # open opencv to get the centroid locations
    app = QApplication(sys.argv)
    stitcher = OpenCVStitcher(img1, img2, img1_centroid, img2_centroid)
    window = stitcher.stitch()
    window.show()
    sys.exit(app.exec_())
