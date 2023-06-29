import cv2
import time

video_writer = cv2.VideoWriter(
    f"test-aaaaaaa.avi", cv2.VideoWriter_fourcc(*"DIVX"), 30, (640, 480)
)
cap = cv2.VideoCapture(0)
time.sleep(2.0)
ret, frame = cap.read()

while ret:
    ret, frame = cap.read()
    print(frame.shape)

    # vidout=cv2.resize(frame,(300,300))

    cv2.imshow("frame", frame)
    video_writer.write(frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

video_writer.release()
cap.release()
exit(0)
