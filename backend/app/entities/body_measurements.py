from dataclasses import dataclass
from datetime import datetime


@dataclass
class BodyMeasurements:
    id: int | None = None
    id_user: int | None = None

    bust: float | None = None
    height: float | None = None
    hip: float | None = None
    inseam_to_ankle: float | None = None
    left_arm: float | None = None
    left_calf: float | None = None
    left_leg: float | None = None
    measure_date: datetime | None = None
    neck: float | None = None
    neck_to_shoulder: float | None = None
    pelvis: float | None = None
    right_arm: float | None = None
    right_calf: float | None = None
    right_leg: float | None = None
    shoulders: float | None = None
    sleeve: float | None = None
    trunk: float | None = None
    waist: float | None = None
