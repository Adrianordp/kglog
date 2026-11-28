from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import get_body_measurements_service
from app.core.exceptions import (
    BodyMeasurementsNotFoundException,
    CannotChangeIdException,
    CannotSetIdException,
    UserNotFoundException,
)
from app.entities.body_measurements import BodyMeasurements
from app.routers.log import LOG
from app.schemas.body_measurements_schema import (
    BodyMeasurementCreate,
    BodyMeasurementRead,
    BodyMeasurementUpdate,
)
from app.services.body_measurements_services import BodyMeasurementsServices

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
    body_measurements_service: Annotated[
        BodyMeasurementsServices, Depends(get_body_measurements_service)
    ],
    body_measurement: BodyMeasurementCreate,
) -> BodyMeasurementRead:
    """
    Create a new body measurement with the provided information.
    """
    LOG.info("create_body_measurement_endpoint")
    LOG.debug("body_measurement: %s", body_measurement)
    entity = BodyMeasurements(**body_measurement.__dict__)
    try:
        measurement = await body_measurements_service.create_body_measurement(
            entity
        )
    except CannotSetIdException as err:
        LOG.error("Cannot set ID: %s", err)
        raise HTTPException(status_code=400, detail=str(err))
    except UserNotFoundException as err:
        LOG.error("User not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))
    measurement_read = BodyMeasurementRead(**measurement.__dict__)
    LOG.info("measurement_read: %s", measurement_read)
    return measurement_read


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
    body_measurements_service: Annotated[
        BodyMeasurementsServices, Depends(get_body_measurements_service)
    ],
) -> list[BodyMeasurementRead]:
    """
    Retrieve a list of all body measurements.
    """
    LOG.info("get_body_measurements_endpoint")
    measurements = await body_measurements_service.get_body_measurements()
    measurement_reads = [
        BodyMeasurementRead(**m.__dict__) for m in measurements
    ]
    LOG.info("measurement_reads: %s", measurement_reads)
    return measurement_reads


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
    id: int,
    body_measurements_service: Annotated[
        BodyMeasurementsServices, Depends(get_body_measurements_service)
    ],
) -> BodyMeasurementRead:
    """
    Retrieve details of a body measurement by its unique ID.
    """
    LOG.info("get_body_measurement_by_id_endpoint")
    LOG.debug("id: %s", id)
    body_measurement = (
        await body_measurements_service.get_body_measurement_by_id(id)
    )

    if not body_measurement:
        LOG.error("Body measurement not found: id=%s", id)
        raise HTTPException(
            status_code=404, detail="Body measurement not found"
        )

    measurement_read = BodyMeasurementRead(**body_measurement.__dict__)
    LOG.info("measurement_read: %s", measurement_read)
    return measurement_read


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
        404: {"description": "User not found"},
    },
)
async def get_body_measurements_by_user_id_endpoint(
    user_id: int,
    body_measurements_service: Annotated[
        BodyMeasurementsServices, Depends(get_body_measurements_service)
    ],
) -> list[BodyMeasurementRead]:
    """
    Retrieve a list of body measurements for a specific user by their unique ID.
    """
    LOG.info("get_body_measurements_by_user_id_endpoint")
    LOG.debug("user_id: %s", user_id)
    try:
        measurements = (
            await body_measurements_service.get_body_measurement_by_user_id(
                user_id
            )
        )
    except UserNotFoundException as err:
        LOG.error("User not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))
    measurement_reads = (
        [BodyMeasurementRead(**m.__dict__) for m in measurements]
        if measurements
        else []
    )
    LOG.info("measurement_reads: %s", measurement_reads)
    return measurement_reads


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
    body_measurements_service: Annotated[
        BodyMeasurementsServices, Depends(get_body_measurements_service)
    ],
) -> BodyMeasurementRead:
    """
    Update the details of an existing body measurement by its unique ID.
    """
    LOG.info("update_body_measurement_endpoint")
    LOG.debug("id: %s", id)
    LOG.debug("body_measurement: %s", body_measurement)
    entity = BodyMeasurements(**body_measurement.__dict__)
    try:
        updated_body_measurement = (
            await body_measurements_service.update_body_measurement(id, entity)
        )
    except BodyMeasurementsNotFoundException as err:
        LOG.error("Body measurement not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))
    except CannotChangeIdException as err:
        LOG.error("Cannot change ID: %s", err)
        raise HTTPException(status_code=400, detail=str(err))

    measurement_read = BodyMeasurementRead(**updated_body_measurement.__dict__)
    LOG.info("measurement_read: %s", measurement_read)
    return measurement_read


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
    id: int,
    body_measurements_service: Annotated[
        BodyMeasurementsServices, Depends(get_body_measurements_service)
    ],
) -> None:
    """
    Delete an existing body measurement by its unique ID.
    """
    LOG.info("delete_body_measurement_endpoint")
    LOG.debug("id: %s", id)
    try:
        await body_measurements_service.delete_body_measurement(id)
    except BodyMeasurementsNotFoundException as err:
        LOG.error("Body measurement not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))
    LOG.info("Body measurement deleted successfully")
