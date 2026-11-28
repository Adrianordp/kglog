from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import get_body_composition_service
from app.core.exceptions import (
    BodyCompositionNotFoundException,
    BodyMeasurementsNotFoundException,
    CannotChangeIdException,
    CannotSetIdException,
    UserNotFoundException,
)
from app.entities.body_composition import BodyComposition
from app.routers.log import LOG
from app.schemas.body_composition_schema import (
    BodyCompositionCreate,
    BodyCompositionRead,
    BodyCompositionUpdate,
)
from app.services.body_composition_services import BodyCompositionServices

router = APIRouter(prefix="/body_composition", tags=["body_composition"])


@router.post(
    "/",
    response_model=BodyCompositionRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new body composition",
    description="Create a new body composition with the provided information.",
    response_description="Details of the created body composition",
    responses={
        201: {"description": "Body composition created successfully"},
        400: {"description": "Invalid input data"},
    },
)
async def create_body_composition_endpoint(
    service: Annotated[
        BodyCompositionServices, Depends(get_body_composition_service)
    ],
    body_composition: BodyCompositionCreate,
) -> BodyCompositionRead:
    """
    Create a new body composition with the provided information.
    """
    LOG.info("create_body_composition_endpoint")
    LOG.debug("body_composition: %s", body_composition)
    entity = BodyComposition(**body_composition.__dict__)
    try:
        composition = await service.create_body_composition(entity)
    except CannotSetIdException as err:
        LOG.error("Cannot set ID: %s", err)
        raise HTTPException(status_code=400, detail=str(err))
    except CannotChangeIdException as err:
        LOG.error("Cannot change ID: %s", err)
        raise HTTPException(status_code=400, detail=str(err))
    except BodyMeasurementsNotFoundException as err:
        LOG.error("Body measurements not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))
    except UserNotFoundException as err:
        LOG.error("User not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))
    composition_read = BodyCompositionRead(**composition.__dict__)
    LOG.info("composition_read: %s", composition_read)
    return composition_read


@router.get(
    "/",
    response_model=list[BodyCompositionRead],
    summary="Get all body compositions",
    description="Retrieve a list of all body compositions.",
    response_description="List of body compositions",
)
async def get_body_compositions_endpoint(
    service: Annotated[
        BodyCompositionServices, Depends(get_body_composition_service)
    ],
) -> list[BodyCompositionRead]:
    """
    Retrieve a list of all body compositions.
    """
    LOG.info("get_body_compositions_endpoint")
    compositions = await service.get_body_compositions()
    composition_reads = [
        BodyCompositionRead(**c.__dict__) for c in compositions
    ]
    LOG.info("composition_reads: %s", composition_reads)
    return composition_reads


@router.get(
    "/{id}",
    response_model=BodyCompositionRead,
    summary="Get body composition by ID",
    description="Retrieve details of a specific body composition by its ID.",
    response_description="Details of the specified body composition",
    responses={
        200: {"description": "Body composition retrieved successfully"},
        404: {"description": "Body composition not found"},
    },
)
async def get_body_composition_by_id_endpoint(
    id: int,
    service: Annotated[
        BodyCompositionServices, Depends(get_body_composition_service)
    ],
) -> BodyCompositionRead:
    """
    Retrieve details of a specific body composition by its ID.
    """
    LOG.info("get_body_composition_by_id_endpoint")
    LOG.debug("id: %s", id)
    body_composition = await service.get_body_composition_by_id(id)
    if not body_composition:
        LOG.error("Body composition not found for id: %s", id)
        raise HTTPException(
            status_code=404, detail="Body composition not found"
        )
    composition_read = BodyCompositionRead(**body_composition.__dict__)
    LOG.info("composition_read: %s", composition_read)
    return composition_read


@router.get(
    "/user/{id_user}",
    response_model=list[BodyCompositionRead],
    summary="Get body compositions by user ID",
    description="Retrieve a list of body compositions for a specific user.",
    response_description="List of body compositions for the specified user",
    responses={
        200: {"description": "Body compositions retrieved successfully"},
        404: {"description": "User not found"},
    },
)
async def get_body_compositions_by_user_id_endpoint(
    id_user: int,
    service: Annotated[
        BodyCompositionServices, Depends(get_body_composition_service)
    ],
) -> list[BodyCompositionRead]:
    """
    Retrieve a list of body compositions for a specific user.
    """
    LOG.info("get_body_compositions_by_user_id_endpoint")
    LOG.debug("id_user: %s", id_user)
    try:
        compositions = await service.get_body_compositions_by_user_id(id_user)
    except UserNotFoundException as err:
        LOG.error("User not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))

    composition_reads = [
        BodyCompositionRead(**c.__dict__) for c in compositions
    ]
    LOG.info("composition_reads: %s", composition_reads)
    return composition_reads


@router.put(
    "/{id}",
    response_model=BodyCompositionRead,
    summary="Update body composition",
    description="Update an existing body composition with the provided information.",
    response_description="Details of the updated body composition",
    responses={
        200: {"description": "Body composition updated successfully"},
        400: {"description": "Invalid input data"},
        404: {"description": "Body composition not found"},
    },
)
async def update_body_composition_endpoint(
    id: int,
    body_composition: BodyCompositionUpdate,
    service: Annotated[
        BodyCompositionServices, Depends(get_body_composition_service)
    ],
) -> BodyCompositionRead:
    """
    Update an existing body composition with the provided information.
    """
    LOG.info("update_body_composition_endpoint")
    LOG.debug("id: %s", id)
    LOG.debug("body_composition: %s", body_composition)
    try:
        updated_composition = await service.update_body_composition(
            id, BodyComposition(**body_composition.__dict__)
        )
    except CannotChangeIdException as err:
        LOG.error("Cannot change ID: %s", err)
        raise HTTPException(status_code=400, detail=str(err))
    except BodyCompositionNotFoundException as err:
        LOG.error("Body composition not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))
    composition_read = BodyCompositionRead(**updated_composition.__dict__)
    LOG.info("composition_read: %s", composition_read)
    return composition_read


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete body composition",
    description="Delete an existing body composition by its ID.",
    responses={
        204: {"description": "Body composition deleted successfully"},
        404: {"description": "Body composition not found"},
    },
)
async def delete_body_composition_endpoint(
    id: int,
    service: Annotated[
        BodyCompositionServices, Depends(get_body_composition_service)
    ],
) -> None:
    """
    Delete an existing body composition by its ID.
    """
    LOG.info("delete_body_composition_endpoint")
    LOG.debug("id: %s", id)
    try:
        await service.delete_body_composition(id)
    except BodyCompositionNotFoundException as err:
        LOG.error("Body composition not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))
    LOG.info("Body composition deleted successfully")
