from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.entities.body_composition import BodyComposition
from app.repositories.body_composition_repository import (
    BodyCompositionRepository,
)
from app.repositories.user_repository import UserRepository
from app.schemas.body_composition_schema import (
    BodyCompositionCreate,
    BodyCompositionRead,
    BodyCompositionUpdate,
)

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
    db: Annotated[AsyncSession, Depends(get_async_db)],
    body_composition: BodyCompositionCreate,
) -> BodyCompositionRead:
    """
    Create a new body composition with the provided information.
    """
    entity = BodyComposition(**body_composition.__dict__)
    repository = BodyCompositionRepository(db)
    composition = await repository.create_body_composition(entity)
    return BodyCompositionRead(**composition.__dict__)


@router.get(
    "/",
    response_model=list[BodyCompositionRead],
    summary="Get all body compositions",
    description="Retrieve a list of all body compositions.",
    response_description="List of body compositions",
)
async def get_body_compositions_endpoint(
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> list[BodyCompositionRead]:
    """
    Retrieve a list of all body compositions.
    """
    repository = BodyCompositionRepository(db)
    compositions = await repository.get_body_compositions()
    return [BodyCompositionRead(**c.__dict__) for c in compositions]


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
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> BodyCompositionRead:
    """
    Retrieve details of a specific body composition by its ID.
    """
    repository = BodyCompositionRepository(db)
    body_composition = await repository.get_body_composition_by_id(id)

    if not body_composition:
        raise HTTPException(
            status_code=404, detail="Body composition not found"
        )

    return BodyCompositionRead(**body_composition.__dict__)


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
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> list[BodyCompositionRead]:
    """
    Retrieve a list of body compositions for a specific user.
    """
    user = await UserRepository(db).get_user_by_id(id_user)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    compositions = await BodyCompositionRepository(
        db
    ).get_body_composition_by_user_id(id_user)
    return [BodyCompositionRead(**c.__dict__) for c in compositions]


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
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> BodyCompositionRead:
    """
    Update an existing body composition with the provided information.
    """
    existing_body_composition = await BodyCompositionRepository(
        db
    ).get_body_composition_by_id(id)

    if not existing_body_composition:
        raise HTTPException(
            status_code=404, detail="Body composition not found"
        )

    updated_composition = await BodyCompositionRepository(
        db
    ).update_body_composition(id, BodyComposition(**body_composition.__dict__))
    return BodyCompositionRead(**updated_composition.__dict__)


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
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> None:
    """
    Delete an existing body composition by its ID.
    """
    try:
        await BodyCompositionRepository(db).delete_body_composition(id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
