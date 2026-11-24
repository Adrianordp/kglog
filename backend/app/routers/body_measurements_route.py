from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.entities.body_measurements import BodyMeasurements
from app.repositories.body_measurements_repository import (
    BodyMeasurementsRepository,
)
from app.schemas.body_measurements_schema import (
    BodyMeasurementCreate,
    BodyMeasurementRead,
    BodyMeasurementUpdate,
)

router = APIRouter(prefix="/body_measurements", tags=["body_measurements"])


@router.post(
    "/",
    response_model=BodyMeasurementRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new body measurement",
    description="Create a new body measurement with the provided information.",
    response_description="Details of the created body measurement",
    responses={
        201: {"description": "Body measurement created successfully"},
        400: {"description": "Invalid input data"},
    },
)
async def create_body_measurement_endpoint(
    db: Annotated[AsyncSession, Depends(get_async_db)],
    body_measurement: BodyMeasurementCreate,
) -> BodyMeasurementRead:
    """
    Create a new body measurement with the provided information.
    """
    entity = BodyMeasurements(**body_measurement.__dict__)
    measurement = await BodyMeasurementsRepository(db).create_body_measurement(
        entity
    )
    return BodyMeasurementRead(**measurement.__dict__)


@router.get(
    "/",
    response_model=list[BodyMeasurementRead],
    summary="Get all body measurements",
    description="Retrieve a list of all body measurements.",
    response_description="List of body measurements",
    responses={
        200: {
            "description": "List of body measurements retrieved successfully"
        },
    },
)
async def get_body_measurements_endpoint(
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> list[BodyMeasurementRead]:
    """
    Retrieve a list of all body measurements.
    """
    measurements = await BodyMeasurementsRepository(db).get_body_measurements()
    return [BodyMeasurementRead(**m.__dict__) for m in measurements]


@router.get(
    "/{id}",
    response_model=BodyMeasurementRead,
    summary="Get a body measurement by ID",
    description="Retrieve details of a body measurement by its unique ID.",
    response_description="Details of the body measurement",
    responses={
        200: {"description": "Body measurement retrieved successfully"},
        404: {"description": "Body measurement not found"},
    },
)
async def get_body_measurement_by_id_endpoint(
    id: int, db: Annotated[AsyncSession, Depends(get_async_db)]
) -> BodyMeasurementRead:
    """
    Retrieve details of a body measurement by its unique ID.
    """
    body_measurement = await BodyMeasurementsRepository(
        db
    ).get_body_measurement_by_id(id)

    if not body_measurement:
        raise HTTPException(
            status_code=404, detail="Body measurement not found"
        )

    return BodyMeasurementRead(**body_measurement.__dict__)


@router.get(
    "/user/{user_id}",
    response_model=list[BodyMeasurementRead],
    summary="Get body measurements by user ID",
    description="Retrieve a list of body measurements for a specific user by their unique ID.",
    response_description="List of body measurements for the specified user",
    responses={
        200: {
            "description": "List of body measurements for the specified user retrieved successfully"
        },
    },
)
async def get_body_measurements_by_user_id_endpoint(
    user_id: int, db: Annotated[AsyncSession, Depends(get_async_db)]
) -> list[BodyMeasurementRead]:
    """
    Retrieve a list of body measurements for a specific user by their unique ID.
    """
    measurements = await BodyMeasurementsRepository(
        db
    ).get_body_measurement_by_user_id(user_id)
    return (
        [BodyMeasurementRead(**m.__dict__) for m in measurements]
        if measurements
        else []
    )


@router.put(
    "/{id}",
    response_model=BodyMeasurementRead,
    summary="Update an existing body measurement",
    description="Update the details of an existing body measurement by its unique ID.",
    response_description="Details of the updated body measurement",
    responses={
        200: {"description": "Body measurement updated successfully"},
        400: {"description": "Invalid input data"},
        404: {"description": "Body measurement not found"},
    },
)
async def update_body_measurement_endpoint(
    id: int,
    body_measurement: BodyMeasurementUpdate,
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> BodyMeasurementRead:
    """
    Update the details of an existing body measurement by its unique ID.
    """
    entity = BodyMeasurements(**body_measurement.__dict__)
    try:
        updated_body_measurement = await BodyMeasurementsRepository(
            db
        ).update_body_measurement(id, entity)
        return BodyMeasurementRead(**updated_body_measurement.__dict__)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a body measurement",
    description="Delete an existing body measurement by its unique ID.",
    responses={
        204: {"description": "Body measurement deleted successfully"},
        404: {"description": "Body measurement not found"},
    },
)
async def delete_body_measurement_endpoint(
    id: int, db: Annotated[AsyncSession, Depends(get_async_db)]
) -> None:
    """
    Delete an existing body measurement by its unique ID.
    """
    try:
        await BodyMeasurementsRepository(db).delete_body_measurement(id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
