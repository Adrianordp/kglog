"""
Schemas for users in app.models.user.
"""

from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field, SecretStr

from app.models.user_model import Gender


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


class UserCreate(UserBase):
    """
    Schema for creating a new user.
    """

    password: SecretStr = Field(
        ..., description="Plain text password for the user", min_length=6
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "john_doe",
                "email": "john_doe@example.com",
                "date_of_birth": "1990-01-01",
                "gender": "MALE",
                "password": "mysecretpassword",
            }
        }
    }


class UserUpdate(BaseModel):
    """
    Schema for updating an existing user.
    """

    username: str | None = Field(
        None, description="Unique username for the user"
    )
    email: EmailStr | None = Field(
        None, description="Unique email address for the user"
    )
    date_of_birth: date | None = Field(
        None, description="Date of birth in YYYY-MM-DD format"
    )
    gender: Gender | None = Field(
        None, description="Gender of the user (e.g., MALE, FEMALE, OTHER)"
    )
    password: SecretStr | None = Field(
        None, description="Plain text password for the user", min_length=6
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "john_doe_updated",
                "email": "john_doe_updated@example.com",
                "date_of_birth": "1990-01-01",
                "gender": "MALE",
                "password": "mynewsecretpassword",
            }
        }
    }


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
