from angel import Angel
import cv2
from pathlib import Path

if __name__ == "__main__":
    # example usage
    ytf = Angel()
    # run whenever you want to load the model
    print("Loading model")

    ytf.setup()
    img_path = str(Path(__file__).parent.parent / "data" / "grass.png")
    img = cv2.imread(img_path)

    # Create a list to store the yielded values
    coordinates = list(ytf.predict(img))
    coordinates_tuple = coordinates[0]

    print(coordinates)
    print(coordinates_tuple)

    # draw a circle on the image
    cv2.circle(img, coordinates_tuple, 2, (255, 255, 255), -1)

    small = cv2.resize(img, (0, 0), fx=3, fy=3)

    cv2.imshow("Image", small)
    cv2.waitKey(0)
