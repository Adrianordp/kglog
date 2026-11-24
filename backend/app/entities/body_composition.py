from dataclasses import dataclass
from datetime import datetime


@dataclass
class BodyComposition:
    id: int | None = None
    id_user: int | None = None
    id_measurements: int | None = None

    bone_kg: float | None = None
    bone_percentage: float | None = None
    fat_kg: float | None = None
    fat_percentage: float | None = None
    is_bone_estimated: bool | None = None
    is_fat_estimated: bool | None = None
    is_muscle_estimated: bool | None = None
    is_visceral_fat_estimated: bool | None = None
    is_water_estimated: bool | None = None
    measure_date: datetime | None = None
    muscle_kg: float | None = None
    muscle_percentage: float | None = None
    visceral_fat: float | None = None
    water_kg: float | None = None
    water_percentage: float | None = None
    weight: float | None = None
