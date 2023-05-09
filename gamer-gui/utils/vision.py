"""Computer Vision functionality for target detection. Should be unused because moved to plane"""
import cv2
import numpy as np
from utils.helpers import timing


def analyze_frame(image):
    """
    Analyze a frame for targets and return information if they are found.

    This function masks out the grass, check contours and their area to look for circles,
    and then returns an image with the closest target circled and the distance to the target.
    app.py sorts these by lowest distance after.
    :param image: opencv image to analyze
    :return: returns circled image and distance if a target is detected, otherwise None
    """
    # get width height to later find the center of the screen
    h, w, _ = image.shape

    # isolate disks by filtering out grass
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (20, 92, 0), (48, 255, 210))
    inv = cv2.bitwise_not(mask)
    erode = cv2.erode(inv, np.ones((7, 7), np.uint8), iterations=1)
    no_grass = cv2.bitwise_and(image, image, mask=erode)

    # contour detection
    gray = cv2.cvtColor(no_grass, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY_INV)
    contours = cv2.findContours(binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    contours = contours[0] if len(contours) == 2 else contours[1]

    min_dist = float("inf")
    return_image = None
    for c in contours:

        # hack to check for circles
        if len(c) > 30 and cv2.contourArea(c) < 50000:

            # compute the center of the contour
            M = cv2.moments(c)
            if M["m00"] != 0:
                # if we're here, we know we got a valid circle
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])
                vdist = cX + 1 - w / 2
                hdist = cY + 1 - h / 2
                distance = np.sqrt(
                    vdist**2 + hdist**2
                )  # calculate distance so we know to pick the closer points
                if distance < min_dist:
                    min_dist = distance
                    target_color = image[cY, cX]
                    # need to int everything
                    return_image = cv2.circle(image, (cX, cY), 30, (255, 255, 255), 5)
    if return_image is not None:
        return return_image, min_dist
    return None


class Target:
    """Store places where we could drop in a list of these objects."""

    def __init__(self, latitude, longitude):
        """
        Initialize Target.

        :param latitude: latitude where detected
        :param longitude: longitude where detected
        """
        self.latitude = latitude
        self.longitude = longitude
