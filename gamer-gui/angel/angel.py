from ultralytics import YOLO
import cv2
from pathlib import Path
import torch
import numpy as np
import os


def letterbox(
    img,
    new_shape=(640, 640),
    color=(114, 114, 114),
    auto=True,
    scaleFill=False,
    scaleup=True,
    stride=32,
):
    """
    Resize the input image to fit within a specified shape while maintaining its aspect ratio.

    Parameters:
    - img (np.ndarray): The input image.
    - new_shape (Union[int, Tuple[int, int]]): The target shape for the image.
    - color (Tuple[int, int, int]): The color of the border added during resizing.
    - auto (bool): If True, compute the minimum rectangle; otherwise, use stretch.
    - scaleFill (bool): If True, stretch the image instead of padding.
    - scaleup (bool): If True, allow scaling up; otherwise, only scale down.
    - stride (int): The stride used for padding.

    Returns:
    Tuple[np.ndarray, Tuple[float, float], Tuple[float, float]]: The resized image, scale ratios, and padding values.
    """

    shape = img.shape[:2]  # current shape [height, width]
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)

    # Scale ratio (new / old)
    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    if not scaleup:  # only scale down, do not scale up
        r = min(r, 1.0)

    # Compute padding
    ratio = r, r  # width, height ratios
    new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]  # wh padding
    if auto:  # minimum rectangle
        dw, dh = np.mod(dw, stride), np.mod(dh, stride)  # wh padding
    elif scaleFill:  # stretch
        dw, dh = 0.0, 0.0
        new_unpad = (new_shape[1], new_shape[0])
        ratio = new_shape[1] / shape[1], new_shape[0] / shape[0]  # width, height ratios

    dw /= 2  # divide padding into 2 sides
    dh /= 2

    if shape[::-1] != new_unpad:  # resize
        img = cv2.resize(img, new_unpad, interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    img = cv2.copyMakeBorder(
        img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color
    )  # add border
    return img, ratio, (dw, dh)


def scale_coords(img1_shape, coords, img0_shape, ratio_pad=None):
    """
    Rescale coordinates from one image shape to another.

    Parameters:
    - img1_shape (Tuple[int, int]): The shape of the source image.
    - coords (np.ndarray): The coordinates (xyxy) to be rescaled.
    - img0_shape (Tuple[int, int]): The shape of the target image.
    - ratio_pad (Union[None, Tuple[Tuple[float, float], Tuple[float, float]]]): Optional ratio and padding values.

    Returns:
    np.ndarray: Rescaled coordinates.
    """
    # Rescale coords (xyxy) from img1_shape to img0_shape
    if ratio_pad is None:  # calculate from img0_shape
        gain = min(
            img1_shape[0] / img0_shape[0], img1_shape[1] / img0_shape[1]
        )  # gain  = old / new
        pad = (img1_shape[1] - img0_shape[1] * gain) / 2, (
            img1_shape[0] - img0_shape[0] * gain
        ) / 2  # wh padding
    else:
        gain = ratio_pad[0][0]
        pad = ratio_pad[1]

    coords[:, [0, 2]] -= pad[0]  # x padding
    coords[:, [1, 3]] -= pad[1]  # y padding
    coords[:, :4] /= gain
    clip_coords(coords, img0_shape)
    return coords


def clip_coords(boxes, img_shape):
    # Clip bounding xyxy bounding boxes to image shape (height, width)
    boxes[:, 0].clamp_(0, img_shape[1])  # x1
    boxes[:, 1].clamp_(0, img_shape[0])  # y1
    boxes[:, 2].clamp_(0, img_shape[1])  # x2
    boxes[:, 3].clamp_(0, img_shape[0])  # y2


class Angel:
    def __init__(self):
        self.model = None

    def setup(self, device="cpu", imgsz=640, stride=32, half=False):
        """
        Set up the Angel object with the YOLO model and configuration.

        Parameters:
        - device (str): The device to use for inference (default is "cpu").
        - imgsz (int): The target size for input images (default is 640).
        - stride (int): The stride used during resizing (default is 32).
        - half (bool): If True, use half-precision floating-point format (default is False).
        """

        # Load the model
        model_path = Path(__file__).parent / "v8kevin15.pt"
        self.model = YOLO(model_path)
        self.device = device
        self.imgsz = imgsz
        self.stride = stride
        self.half = half

    def predict(self, img_hat):
        """
        Make predictions on the input image using the YOLO model.

        Parameters:
        - img_hat (np.ndarray): The input image.

        Returns:
        List[Tuple[int, int]]: A list of predicted coordinates (x, y).
        """

        # resize the image
        img = letterbox(img_hat, self.imgsz, stride=self.stride)[0]
        img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, to 3x416x416
        img = np.ascontiguousarray(img)
        img = torch.from_numpy(img).to(self.device)
        img = img.half() if self.half else img.float()  # uint8 to fp16/32
        img /= 255.0  # 0 - 255 to 0.0 - 1.0
        if img.ndimension() == 3:
            img = img.unsqueeze(0)

        predictions = self.model(img)

        for i, prediction in enumerate(predictions):
            det = torch.clone(prediction.boxes.xyxy)

            if len(predictions):
                det[:, :4] = scale_coords(
                    img.shape[2:], det[:, :4], img_hat.shape
                ).round()
                for xyxy in reversed(det):
                    yield int((xyxy[0].item() + int(xyxy[2].item())) / 2), int(
                        (xyxy[1].item() + int(xyxy[3].item())) / 2
                    )


if __name__ == "__main__":
    angel = Angel()
    angel.setup()

    img_path = os.getcwd() + "\gamer-gui\data\grass.png"

    img = cv2.imread(img_path)

    predictions = list(angel.predict(img))
    print(predictions)
