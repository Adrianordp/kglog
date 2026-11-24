"""
This model represents the body measurements of a user, including:

- date of measurement
- height
- neck circumference
- neck to shoulder length
- sleeve length
- bust circumference (widest point)
- left arm circumference (widest point)
- right arm circumference (widest point)
- waist circumference (narrowest point)
- hip circumference (widest point)
- inseam to ankle length
- left leg circumference (widest point)
- right leg circumference (widest point)
- left_calf circumference (widest point)
- right_calf circumference (widest point)
- shoulders width (widest point)
- trunk length from the top of the widest point on the pelvis (iliac crest) to
    the vertical level of the bottom of the jaw bone
- pelvis width (between the iliac spines of the pelvis)

This model is used to track the user's body measurements over time, which can be
useful for tracking fitness and health progress.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.entities.body_measurements import BodyMeasurements
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.user_model import UserModel


class BodyMeasurementsModel(Base):
    __tablename__ = "body_measurements"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    id_user: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )

    measure_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    height: Mapped[float] = mapped_column(Float)
    neck: Mapped[float] = mapped_column(Float)
    neck_to_shoulder: Mapped[float] = mapped_column(Float)
    sleeve: Mapped[float] = mapped_column(Float)
    bust: Mapped[float] = mapped_column(Float)
    left_arm: Mapped[float] = mapped_column(Float)
    right_arm: Mapped[float] = mapped_column(Float)
    waist: Mapped[float] = mapped_column(Float)
    hip: Mapped[float] = mapped_column(Float)
    inseam_to_ankle: Mapped[float] = mapped_column(Float)
    left_leg: Mapped[float] = mapped_column(Float)
    right_leg: Mapped[float] = mapped_column(Float)
    left_calf: Mapped[float] = mapped_column(Float)
    right_calf: Mapped[float] = mapped_column(Float)
    shoulders: Mapped[float] = mapped_column(Float)
    trunk: Mapped[float] = mapped_column(Float)
    pelvis: Mapped[float] = mapped_column(Float)

    user: Mapped["UserModel"] = relationship(
        "UserModel", back_populates="body_measurements"
    )

    def to_entity(self) -> BodyMeasurements:
        return BodyMeasurements(
            id=self.id,
            id_user=self.id_user,
            measure_date=self.measure_date,
            height=self.height,
            neck=self.neck,
            neck_to_shoulder=self.neck_to_shoulder,
            sleeve=self.sleeve,
            bust=self.bust,
            left_arm=self.left_arm,
            right_arm=self.right_arm,
            waist=self.waist,
            hip=self.hip,
            inseam_to_ankle=self.inseam_to_ankle,
            left_leg=self.left_leg,
            right_leg=self.right_leg,
            left_calf=self.left_calf,
            right_calf=self.right_calf,
            shoulders=self.shoulders,
            trunk=self.trunk,
            pelvis=self.pelvis,
        )

    @classmethod
    def from_entity(cls, entity: BodyMeasurements) -> "BodyMeasurementsModel":
        return cls(
            id=entity.id,
            id_user=entity.id_user,
            measure_date=entity.measure_date,
            height=entity.height,
            neck=entity.neck,
            neck_to_shoulder=entity.neck_to_shoulder,
            sleeve=entity.sleeve,
            bust=entity.bust,
            left_arm=entity.left_arm,
            right_arm=entity.right_arm,
            waist=entity.waist,
            hip=entity.hip,
            inseam_to_ankle=entity.inseam_to_ankle,
            left_leg=entity.left_leg,
            right_leg=entity.right_leg,
            left_calf=entity.left_calf,
            right_calf=entity.right_calf,
            shoulders=entity.shoulders,
            trunk=entity.trunk,
            pelvis=entity.pelvis,
        )
