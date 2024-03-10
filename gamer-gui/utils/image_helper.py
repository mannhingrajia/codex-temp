"""
This file contains helper functions for the image processing in Gamer GUI.
"""

import colorsys

import imutils
import cv2
import numpy as np
from PySide6.QtGui import QImage, QPixmap
import io
import base64
from PIL import Image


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


def image_to_base64(stitched_image):
    byte_arr = io.BytesIO()
    stitched_image_pil = cv2.cvtColor(stitched_image, cv2.COLOR_BGR2RGB)
    stitched_image_pil = Image.fromarray(stitched_image_pil)
    width, height = stitched_image_pil.size
    stitched_image_pil.save(byte_arr, format="PNG")
    base64_image = base64.b64encode(byte_arr.getvalue()).decode("utf-8")

    return base64_image, width, height
