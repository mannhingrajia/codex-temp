from dataclasses import dataclass


@dataclass
class TargetPrediction:
    """Example of predicted target data we would receive from gamergui or vision"""

    lat: float
    long: float
    colour: str  # hex code, easier to use than rgb/bgr
    human: True


@dataclass
class AtlasDataPacket:
    """Example of data that that Atlas should consume at every step"""

    lat: float
    long: float
    altitude: float
    plane_state: str
