"""
This model represents the body composition of a user, including:

- date of measurement
- weight [kg]
- body fat [%]
- body fat [kg]
- muscle [%]
- muscle [kg]
- bone [%]
- bone [kg]
- water [%]
- water [kg]
- visceral fat [cm2]

This model is used to track the user's body composition over time, which can be
useful for tracking fitness and health progress.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.entities.body_composition import BodyComposition
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.user_model import UserModel


class BodyCompositionModel(Base):
    __tablename__ = "body_compositions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    id_user: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    id_measurements: Mapped[int | None] = mapped_column(
        ForeignKey("body_measurements.id", ondelete="SET NULL")
    )

    measure_date: Mapped[datetime] = mapped_column(DateTime)
    weight: Mapped[float] = mapped_column(Float)

    fat_percentage: Mapped[float | None] = mapped_column(Float)
    fat_kg: Mapped[float | None] = mapped_column(Float)
    muscle_percentage: Mapped[float | None] = mapped_column(Float)
    muscle_kg: Mapped[float | None] = mapped_column(Float)
    bone_percentage: Mapped[float | None] = mapped_column(Float)
    bone_kg: Mapped[float | None] = mapped_column(Float)
    water_percentage: Mapped[float | None] = mapped_column(Float)
    water_kg: Mapped[float | None] = mapped_column(Float)
    visceral_fat: Mapped[float | None] = mapped_column(Float)

    is_fat_estimated: Mapped[bool | None] = mapped_column(default=None)
    is_muscle_estimated: Mapped[bool | None] = mapped_column(default=None)
    is_bone_estimated: Mapped[bool | None] = mapped_column(default=None)
    is_water_estimated: Mapped[bool | None] = mapped_column(default=None)
    is_visceral_fat_estimated: Mapped[bool | None] = mapped_column(default=None)

    user: Mapped["UserModel"] = relationship(
        "UserModel", back_populates="body_compositions"
    )

    def to_entity(self) -> BodyComposition:
        return BodyComposition(
            id=self.id,
            id_user=self.id_user,
            id_measurements=self.id_measurements,
            measure_date=self.measure_date,
            weight=self.weight,
            fat_percentage=self.fat_percentage,
            fat_kg=self.fat_kg,
            muscle_percentage=self.muscle_percentage,
            muscle_kg=self.muscle_kg,
            bone_percentage=self.bone_percentage,
            bone_kg=self.bone_kg,
            water_percentage=self.water_percentage,
            water_kg=self.water_kg,
            visceral_fat=self.visceral_fat,
            is_fat_estimated=self.is_fat_estimated,
            is_muscle_estimated=self.is_muscle_estimated,
            is_bone_estimated=self.is_bone_estimated,
            is_water_estimated=self.is_water_estimated,
            is_visceral_fat_estimated=self.is_visceral_fat_estimated,
        )

    @classmethod
    def from_entity(cls, entity: BodyComposition) -> "BodyCompositionModel":
        return cls(
            id=entity.id,
            id_user=entity.id_user,
            id_measurements=entity.id_measurements,
            measure_date=entity.measure_date,
            weight=entity.weight,
            fat_percentage=entity.fat_percentage,
            fat_kg=entity.fat_kg,
            muscle_percentage=entity.muscle_percentage,
            muscle_kg=entity.muscle_kg,
            bone_percentage=entity.bone_percentage,
            bone_kg=entity.bone_kg,
            water_percentage=entity.water_percentage,
            water_kg=entity.water_kg,
            visceral_fat=entity.visceral_fat,
            is_fat_estimated=entity.is_fat_estimated,
            is_muscle_estimated=entity.is_muscle_estimated,
            is_bone_estimated=entity.is_bone_estimated,
            is_water_estimated=entity.is_water_estimated,
            is_visceral_fat_estimated=entity.is_visceral_fat_estimated,
        )
