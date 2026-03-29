
from pydantic import BaseModel, Field, EmailStr
from datetime import date, datetime
from enum import Enum

class Gender(str, Enum):
    """Enum for user gender."""
    MALE = "MALE"
    FEMALE = "FEMALE"
    OTHER = "OTHER"


class UserBase(BaseModel):
    """
    Base schema for user.
    """

    username: str = Field(..., description="Unique username for the user")
    email: EmailStr = Field(
        ..., description="Unique email address for the user"
    )
    date_of_birth: date = Field(
        ..., description="Date of birth in YYYY-MM-DD format"
    )
    gender: Gender = Field(
        ..., description="Gender of the user (e.g., MALE, FEMALE, OTHER)"
    )

class UserRead(UserBase):
    """
    Schema for reading a user.
    """

    id: int = Field(..., description="Unique identifier of the user")
    created_at: datetime = Field(
        ..., description="Timestamp with timezone when the user was created"
    )
    updated_at: datetime = Field(
        ...,
        description="Timestamp with timezone when the user was last updated",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "username": "john_doe",
                "email": "john_doe@example.com",
                "date_of_birth": "1990-01-01",
                "gender": "MALE",
                "created_at": "2023-01-01 00:00:00+00:00",
                "updated_at": "2023-01-01 00:00:00+00:00",
            }
        }
    }