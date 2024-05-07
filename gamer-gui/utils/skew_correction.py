import math
import numpy as np
import cv2


def remap_point(point, pitch, roll, zc, f):
    # Convert angles from degrees to radians
    roll = math.radians(roll)
    pitch = -math.radians(pitch)  # Inverted due to axis direction difference

    # Roll (γ) and Pitch (ϑ) transformation matrices
    G = np.array(
        [
            [math.cos(roll), math.sin(roll), 0],
            [-math.sin(roll), math.cos(roll), 0],
            [0, 0, 1],
        ]
    )

    T = np.array(
        [
            [1, 0, 0],
            [0, math.cos(pitch), math.sin(pitch)],
            [0, -math.sin(pitch), math.cos(pitch)],
        ]
    )

    # Source vector
    A = np.array([point[1], zc, point[0]])

    # Perspective transformation
    A = np.dot(G, np.dot(T, A))

    # Projected coordinates
    x = A[2] * f / A[1]
    y = A[0] * f / A[1]

    return (x, y)


def perspective_correction(img, pitch, roll):
    pitch, roll = -roll, -pitch  # Inverted due to axis direction difference
    h, w = img.shape[:2]

    f = h // 3  # Approximate focal length in pixels
    zc = h // 3

    # Coordinates in the optical center
    cx, cy = w / 2, h / 2

    # Corners of the original and new image
    input_quad = np.float32([[0, 0], [0, h], [w, h], [w, 0]])
    output_quad = np.zeros((4, 2), dtype=np.float32)

    # Apply remap for each corner
    for i, point in enumerate(input_quad):
        point = remap_point((point[0] - cx, point[1] - cy), pitch, roll, zc, f)
        output_quad[i] = (point[0] + cx, point[1] + cy)

    # Perspective transformation matrix
    matrix = cv2.getPerspectiveTransform(input_quad, output_quad)

    # Apply perspective warp
    corrected_img = cv2.warpPerspective(img, matrix, (w, h))

    return corrected_img
