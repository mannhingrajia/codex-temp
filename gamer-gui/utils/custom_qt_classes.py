import logging

from PySide6.QtWidgets import QTextEdit, QSizePolicy, QLabel


class QPlainTextEditLogger(logging.Handler):
    """Class that makes the Python logging module also log to a text edit box."""

    def __init__(self, parent):
        super().__init__()

        self.widget = QTextEdit()
        self.widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.widget.setStyleSheet(
            "color: white;\n background-color: #0D1B28; \n border-radius: 5px;"
        )
        parent.setWidget(self.widget)
        self.widget.setReadOnly(True)

    def emit(self, record):
        msg = self.format(record)
        self.widget.append(msg)

    def write(self, m):
        pass


class GalleryImage(QLabel):
    """
    Label object that gets put into the gamer gui gallery at the bottom.
    Has the timestmap, and the image in two sizes
    """

    def __init__(self, timestamp, frame_medium, frame_small):
        super().__init__()
        self.timestamp = timestamp
        self.frame_medium = frame_medium
        self.frame_small = frame_small


class StagingImage(QLabel):
    """
    Label used once we save something to the staging area.

    Should store the required information to pass to the x algorithm.
    """

    def __init__(self, timestamp, colour, centroid, original_frame):
        super().__init__()
        self.timestamp = timestamp
        self.colour = colour
        self.centroid = centroid
        self.original_frame = original_frame
