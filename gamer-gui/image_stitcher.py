import cv2
from PIL import Image
import numpy as np

import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QVBoxLayout,
    QSlider,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QImage


class CantOpenCVStitchError(Exception):
    pass


class CustomStitcher(QMainWindow):
    # does not work, TODO, maybe with tkinter
    def __init__(self, img1, img2, img1_centroid, img2_centroid, logger=None):
        super().__init__()

        self.setWindowTitle("Custom Stitcher")

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)

        self.rotation_slider = QSlider(Qt.Horizontal)
        self.rotation_slider.setRange(-90, 90)
        self.rotation_slider.setValue(0)
        self.rotation_slider.setTickInterval(10)
        self.rotation_slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        self.scale_slider = QSlider(Qt.Horizontal)
        self.scale_slider.setRange(50, 200)
        self.scale_slider.setValue(100)
        self.scale_slider.setTickInterval(10)
        self.scale_slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        self.rotation_slider.valueChanged.connect(self.update_image)
        self.scale_slider.valueChanged.connect(self.update_image)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        layout.addWidget(self.image_label)
        layout.addWidget(self.rotation_slider)
        layout.addWidget(self.scale_slider)
        central_widget.setLayout(layout)

        self.img1 = cv2.cvtColor(img1, cv2.COLOR_BGR2RGB)
        self.img2 = cv2.cvtColor(img2, cv2.COLOR_BGR2RGB)
        self.centroid1 = img1_centroid
        self.centroid2 = img2_centroid
        self.update_image()

    def update_image(self):
        rotation = self.rotation_slider.value()
        scale = self.scale_slider.value() / 100.0
        composite = self.get_rotated_scaled_image(rotation, scale)
        # rescale to fit in the window
        # rescale factor = 0.3
        composite = cv2.resize(composite, (0, 0), fx=0.1, fy=0.1)
        height, width, channel = composite.shape
        bytes_per_line = channel * width
        q_image = QImage(
            composite.data, width, height, bytes_per_line, QImage.Format_RGB888
        )
        pixmap = QPixmap.fromImage(q_image)
        self.image_label.setPixmap(pixmap)

    def get_rotated_scaled_image(self, rotation, scale):
        canvas = Image.new(
            "RGBA", (self.img1.shape[1], self.img1.shape[0] * 2), (0, 0, 0, 0)
        )
        img1_pil = Image.fromarray(self.img1)
        img1_pil = img1_pil.convert("RGBA")
        canvas.paste(img1_pil, (0, self.img1.shape[0]))
        img2_pil = Image.fromarray(self.img2)
        img2_pil = img2_pil.convert("RGBA")
        img2_pil = img2_pil.rotate(
            rotation, expand=True, fillcolor=(255, 255, 255, 255)
        )
        img2_pil = img2_pil.resize(
            (int(img2_pil.width * scale), int(img2_pil.height * scale))
        )
        canvas.paste(img2_pil, (0, 0))
        composite = cv2.cvtColor(np.array(canvas), cv2.COLOR_RGBA2BGRA)
        return composite


class OpenCVStitcher:
    """
    Class to stitch two images together and find the centers of the images after stitching.

    Tries using OpenCV's stitcher at first, if that fails, uses manual stitching with sliders.
    Centers are returned with the origin at the bottom-left corner of the image, cartesian style.
    """

    def __init__(self, img1, img2, logger=None):
        """Initialize stitcher."""
        self.logger = logger
        self.img1 = img1
        self.img2 = img2
        self.target_centroid_xy = None

    def stitch(self):
        """
        Stitch together two images using OpenCV, find the centers of the two images after stitching, and find
        the center of the target after using an opencv popup.
        """
        image1 = self.img1.copy()
        image2 = self.img2.copy()
        img1_center_xy = None
        img2_center_xy = None
        image1_gray = cv2.cvtColor(image1, cv2.COLOR_BGR2GRAY)
        image2_gray = cv2.cvtColor(image2, cv2.COLOR_BGR2GRAY)
        # back to colour so we can add coloured dots
        image1 = cv2.cvtColor(image1_gray, cv2.COLOR_GRAY2BGR)
        image2 = cv2.cvtColor(image2_gray, cv2.COLOR_GRAY2BGR)
        h1, w1 = image1.shape[:2]
        h2, w2 = image2.shape[:2]

        image1[round(h1 / 2), round(w1 / 2)] = (0, 0, 255)  # red dot for image 1
        image1[round(h1 / 2) + 1, round(w1 / 2)] = (0, 0, 255)  # red dot for image 1
        image2[round(h2 / 2), round(w2 / 2)] = (255, 0, 0)  # blue dot for image 2
        image2[round(h2 / 2) + 1, round(w2 / 2)] = (255, 0, 0)  # blue dot for image 2

        stitcher = cv2.Stitcher.create(mode=1)
        (status, output) = stitcher.stitch([image1, image2])
        (status2, output2) = stitcher.stitch([image2, image1])

        if status != cv2.STITCHER_OK and status2 != cv2.STITCHER_OK:
            self.logger.info("Stitching failed")
            raise CantOpenCVStitchError("Stitcher failed")
        else:
            self.logger.info(f"Stitching passed: {status == 0}, {status2 == 0}")

        reddest = 0
        bluest = 0
        reddest_pixel = 0
        bluest_pixel = 0
        # Get the height and width of the image
        if output is not None:
            # track reddest and bluest pixels to see if they were wrong when stitcher "fails"

            out_height, out_width = output.shape[:2]

            # Iterate through all pixels
            for y in range(out_height):
                for x in range(out_width):
                    b, g, r = output[y, x]
                    # Check if the pixel is red
                    if r >= 200 and g <= 50 and b <= 50:
                        img1_center_xy = (x, out_height - y)
                    # Check if the pixel is blue
                    if r <= 50 and g <= 50 and b >= 200:
                        img2_center_xy = (x, out_height - y)
                    if r > reddest:
                        reddest = r
                        reddest_pixel = (x, y)
                    if b > bluest:
                        bluest = b
                        bluest_pixel = (x, y)

        if output2 is not None:
            out_height2, out_width2 = output2.shape[:2]
            reddest = 0
            bluest = 0
            reddest_pixel = 0
            bluest_pixel = 0
            for y in range(out_height2):
                for x in range(out_width2):
                    b, g, r = output2[y, x]
                    # Check if the pixel is red
                    if r >= 180 and g <= 50 and b <= 50:
                        img1_center_xy = (x, out_height2 - y)
                    # Check if the pixel is blue
                    if r <= 50 and g <= 50 and b >= 180:
                        img2_center_xy = (x, out_height2 - y)
                    if r > reddest:
                        reddest = r
                        reddest_pixel = (x, y)
                    if b > bluest:
                        bluest = b
                        bluest_pixel = (x, y)

        if img1_center_xy is not None and img2_center_xy is not None:
            self.logger.info(f"Centers found: {img1_center_xy}, {img2_center_xy}")
        else:
            # if they're not automatically found, let the user decide if the reddest and bluest pixels are the centers
            self.logger.info(f"Centers not found: {img1_center_xy}, {img2_center_xy}")
            output = cv2.circle(output, reddest_pixel, 5, (0, 0, 255), -1)
            output = cv2.circle(output, bluest_pixel, 5, (255, 0, 0), -1)
            cv2.imshow(
                "Centers not found, best guess shown. Enter to accept, esc to exit",
                output,
            )
            key = cv2.waitKey(1) & 0xFF
            if key == 13:
                img1_center_xy = reddest_pixel
                img2_center_xy = bluest_pixel
            else:
                cv2.destroyAllWindows()
                raise CantOpenCVStitchError("Centers not found")

        if output is None and output2 is None:
            self.logger.info("No output image was made, stitching failed")
            raise CantOpenCVStitchError("No output image was made, stitching failed")

        output_image = output if output is not None else output2
        window_name = "Click centroid and press enter if good, esc if bad"
        cv2.namedWindow(window_name)
        cv2.setMouseCallback(window_name, self.mouse_callback)
        while True:
            # Display the image with the dot
            image_to_display = output_image.copy()
            # add the centers to output_image for sanity check
            image_to_display = cv2.circle(
                image_to_display, img1_center_xy, 5, (0, 0, 255), -1
            )
            image_to_display = cv2.circle(
                image_to_display, img2_center_xy, 5, (255, 0, 0), -1
            )

            if self.target_centroid_xy is not None:
                cv2.circle(
                    image_to_display, self.target_centroid_xy, 5, (0, 255, 0), -1
                )  # Draw a green dot
            image_to_display = cv2.cvtColor(image_to_display, cv2.COLOR_RGB2BGR)
            cv2.imshow(window_name, image_to_display)

            # Check for 's' key press to break the loop
            key = cv2.waitKey(1) & 0xFF
            # enter key exits image, but only if we've clicked a center
            if key == 13 and self.target_centroid_xy is not None:
                break
            elif key == 27:  # centers look bad, exit
                cv2.destroyAllWindows()
                raise CantOpenCVStitchError("Centers look bad, exit")

        cv2.destroyAllWindows()
        centroid_pos = (
            self.target_centroid_xy[0],
            output_image.shape[0] - self.target_centroid_xy[1],
        )

        return output_image, img1_center_xy, img2_center_xy, centroid_pos

    def mouse_callback(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.target_centroid_xy = (x, y)


if __name__ == "__main__":
    from pathlib import Path

    data_path = Path(__file__).resolve().parent / "data" / "ground_truth_dataset"
    img1 = cv2.imread(str(data_path / "DJI_0130.JPG"))
    img1_centroid = (2140, 171)
    img2 = cv2.imread(str(data_path / "DJI_0141.JPG"))
    img2_centroid = (2134, 1901)
    # open opencv to get the centroid locations
    app = QApplication(sys.argv)
    window = CustomStitcher(img1, img2, img1_centroid, img2_centroid)
    window.show()
    sys.exit(app.exec_())
