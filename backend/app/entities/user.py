from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum


class Gender(Enum):
    MALE = "MALE"
    FEMALE = "FEMALE"
    OTHER = "OTHER"


@dataclass
class User:
    id: int | None = None

    username: str | None = None
    email: str | None = None
    password_hash: str | None = None
    date_of_birth: date | None = None
    gender: Gender | None = None

    created_at: datetime | None = None
    updated_at: datetime | None = None
