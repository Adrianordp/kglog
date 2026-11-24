"""
This model represents a user, including:

- username
- email
- password hash
- date of birth
- gender
- created at
- updated at

This model is used to store and manage user information
"""

from datetime import UTC, date, datetime

from sqlalchemy import Date, DateTime, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.entities.user import Gender
from app.models.base import Base
from app.models.body_composition_model import BodyCompositionModel
from app.models.body_measurements_model import BodyMeasurementsModel


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String(128))
    date_of_birth: Mapped[date] = mapped_column(Date)
    gender: Mapped[Gender] = mapped_column(Enum(Gender))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    body_compositions: Mapped[list["BodyCompositionModel"]] = relationship(
        "BodyCompositionModel",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    body_measurements: Mapped[list["BodyMeasurementsModel"]] = relationship(
        "BodyMeasurementsModel",
        back_populates="user",
        cascade="all, delete-orphan",
    )
