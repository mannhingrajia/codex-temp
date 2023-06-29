"""Computer Vision functionality for target detection."""
import cv2
import numpy as np
from timeit import default_timer as timer


def mask_grass(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (20, 92, 0), (48, 255, 210))
    inv = cv2.bitwise_not(mask)
    erode = cv2.erode(inv, np.ones((7, 7), np.uint8), iterations=1)
    no_grass = cv2.bitwise_and(image, image, mask=erode)

    # contour detection
    gray = cv2.cvtColor(no_grass, cv2.COLOR_BGR2GRAY)

    return gray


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
    gray = mask_grass(image)
    gray = cv2.medianBlur(gray, 9)
    _, binary = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY_INV)
    contours = cv2.findContours(binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    contours = contours[0] if len(contours) == 2 else contours[1]

    min_dist = float("inf")
    min_center = None
    for c in contours:
        # hack to check for circles
        if len(c) > 30 and 50000 > cv2.contourArea(c) > 200:
            # compute the center of the contour
            M = cv2.moments(c)
            if M["m00"] != 0:
                # if we're here, we know we got a valid circle
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])
                vdist = cX + 1 - w / 2
                hdist = cY + 1 - h / 2
                distance = np.sqrt(vdist**2 + hdist**2)  # minor optimization:
                # don't square root, sqrt(x) and x are both increasing so who cares

                if distance < min_dist:
                    min_dist = distance
                    min_center = (cX, cY)
    if min_dist == float("inf"):
        return None
    imagec = image.copy()
    cv2.circle(imagec, min_center, 30, (255, 255, 255), 5)
    return (
        round(min_dist, 2),
        imagec,
    )  # return image is unused in main algorithm but useful for checking algo


def analyze_frame_hough(image, canny1, canny2, minRad, maxRad):
    h, w, _ = image.shape
    gray = mask_grass(image)

    gray = cv2.medianBlur(gray, 5)

    dp = 1.5  # https://stackoverflow.com/questions/33544411/in-the-circle-hough-transform-what-is-the-inverse-ratio-of-accumulator-resoluti/33545904#33545904
    min_dist = 200  # 20ft/172ft * 1920 ~= 220. 172 ft calc'd from assumed FOV of 120 and height of 50 ft
    # 100, 30 are default canny1 and 2
    circles = cv2.HoughCircles(
        gray,
        cv2.HOUGH_GRADIENT,
        dp,
        min_dist,
        param1=canny1,
        param2=canny2,
        minRadius=minRad,
        maxRadius=maxRad,
    )

    if circles is None:
        return None

    circles = np.uint16(np.around(circles))
    min_dist = float("inf")
    min_center = (0, 0)
    if len(circles) == 0:
        return None
    for i in circles[0, :]:
        cX, cY = i[0], i[1]
        min_dist = float("inf")
        # circle outline
        radius = i[2]
        vdist = cX + 1 - w / 2
        hdist = cY + 1 - h / 2
        distance = vdist**2 + hdist**2  # minor optimization:
        # don't square root, sqrt(x) and x are both increasing so who cares

        if distance < min_dist:
            min_dist = distance
            min_center = (cX, cY)
    imagec = image.copy()
    cv2.circle(imagec, min_center, 30, (255, 255, 255), 5)
    return min_dist, imagec


def benchmark(list_of_functions, video_path, labels):
    cap = cv2.VideoCapture(video_path)
    count = 0
    while cap.isOpened():
        count += 1
        ret, frame = cap.read()
        output = []
        any_found = False
        for funct, label in zip(list_of_functions, labels):
            start = timer()
            vision_res = funct(frame)
            end = timer()
            duration = round(end - start, 4)
            framec = frame.copy()
            font = cv2.FONT_HERSHEY_SIMPLEX
            if vision_res is None:
                cv2.putText(
                    framec, label + f": {duration}s", (10, 1000), font, 3, (0, 0, 0), 10
                )
                output.append(framec)
            else:
                any_found = True
                circled = vision_res[1]
                cv2.putText(
                    circled,
                    label + f": {duration}s",
                    (10, 1000),
                    font,
                    3,
                    (0, 0, 0),
                    10,
                )
                output.append(circled)
        if any_found:
            all_ims = cv2.hconcat(output)

            win_name = f"Frame + {count}"
            cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)
            cv2.imshow(win_name, all_ims)
            cv2.resizeWindow(win_name, all_ims.shape[1] // 4, all_ims.shape[0] // 4)
            cv2.waitKey(0)
            cv2.destroyAllWindows()


def compare_score(ground_truth_fn, test_fn, video_path):
    cap = cv2.VideoCapture(video_path)
    count = 0
    ground_count = 0
    test_count = 0
    while cap.isOpened():
        count += 1
        ret, frame = cap.read()
        if frame is None:
            break
        gnd_res = ground_truth_fn(frame)
        test_res = test_fn(frame)
        if gnd_res is None:
            continue
        else:
            if test_res is not None:
                test_count += 1
            ground_count += 1
    print(f"Score: {test_count / ground_count * 100}%")


class Target:
    """Store places where we could drop in a list of these objects."""

    def __init__(self, latitude, longitude, image=None):
        """
        Initialize Target.

        :param latitude: latitude where detected
        :param longitude: longitude where detected
        """
        self.latitude = latitude
        self.longitude = longitude
        self.image = image


def run_benchmark():
    functions = [analyze_frame]
    labels = ["Green Mask + Contour"]
    # frame, canny 1, canny 2, min radius, max radius
    # normal
    functions.append(lambda x: analyze_frame_hough(x, 100, 30, 0, 60))
    labels.append("85%?")
    # smaller radius tolerance
    functions.append(lambda x: analyze_frame_hough(x, 100, 20, 5, 60))
    labels.append("minr 5")

    functions.append(lambda x: analyze_frame_hough(x, 100, 20, 10, 60))
    labels.append("minr 10")

    benchmark(functions, "grassrunway.mp4", labels)


if __name__ == "__main__":  # if python vision.py rather than by import, run benchmark
    run_benchmark()  # used to find good starting parameters for hough, make sure circles are correct
    # compare best hough with green mask, narrowing in on best params
    test_fn = lambda x: analyze_frame_hough(x, 100, 20, 10, 60)
    compare_score(analyze_frame, test_fn, "test_0.mp4")
