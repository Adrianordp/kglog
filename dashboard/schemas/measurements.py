"""
Schemas for body measurements in app.models.body_measurements.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class MeasurementBase(BaseModel):
    """
    Base schema for body measurements.
    """

    measure_date: datetime = Field(
        ..., description="Date of measurement in YYYY-MM-DDTHH:MM:SS format"
    )
    height: int = Field(..., description="Height in centimeters", gt=0)
    neck: int = Field(
        ..., description="Neck widest circumference in centimeters", gt=0
    )
    neck_to_shoulder: int = Field(
        ..., description="Neck to shoulder length in centimeters", gt=0
    )
    sleeve: int = Field(..., description="Sleeve length in centimeters", gt=0)
    bust: int = Field(
        ..., description="Bust widest circumference in centimeters", gt=0
    )
    left_arm: int = Field(
        ..., description="Left arm widest circumference in centimeters", gt=0
    )
    right_arm: int = Field(
        ..., description="Right arm widest circumference in centimeters", gt=0
    )
    waist: int = Field(
        ..., description="Waist narrowest circumference in centimeters", gt=0
    )
    hip: int = Field(
        ..., description="Hip widest circumference in centimeters", gt=0
    )
    inseam_to_ankle: int = Field(
        ..., description="Inseam to ankle length in centimeters", gt=0
    )
    left_leg: int = Field(
        ..., description="Left leg widest circumference in centimeters", gt=0
    )
    right_leg: int = Field(
        ..., description="Right leg widest circumference in centimeters", gt=0
    )
    left_calf: int = Field(
        ..., description="Left calf widest circumference in centimeters", gt=0
    )
    right_calf: int = Field(
        ..., description="Right calf widest circumference in centimeters", gt=0
    )
    shoulders: int = Field(
        ..., description="Shoulders width (widest point) in centimeters", gt=0
    )
    trunk: int = Field(
        ...,
        description=(
            "Trunk length from the top of the widest point on the pelvis "
            "(iliac crest) to the vertical level of the bottom of the jaw "
            "bone in centimeters"
        ),
        gt=0,
    )
    pelvis: int = Field(
        ...,
        description=(
            "Pelvis width (between iliac spines of the pelvis) in centimeters"
        ),
        gt=0,
    )



class MeasurementRead(MeasurementBase):
    """
    Schema for reading a body measurement.
    """

    id: int = Field(
        ..., description="Unique identifier of the body measurement"
    )
    id_user: int = Field(
        ...,
        description="Identifier of the user to whom the measurement belongs",
    )

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": 1,
                "id_user": 1,
                "measure_date": "2024-01-01T00:00:00",
                "height": 175,
                "neck": 40,
                "neck_to_shoulder": 15,
                "sleeve": 60,
                "bust": 100,
                "left_arm": 35,
                "right_arm": 35,
                "waist": 80,
                "hip": 95,
                "inseam_to_ankle": 80,
                "left_leg": 50,
                "right_leg": 50,
                "left_calf": 35,
                "right_calf": 35,
                "shoulders": 50,
                "trunk": 50,
                "pelvis": 30,
            }
        },
    }