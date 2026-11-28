from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import get_user_service
from app.core.exceptions import (
    CannotChangeIdException,
    CannotSetIdException,
    UserNotFoundException,
)
from app.core.security import get_password_hash
from app.entities.user import User
from app.routers.log import LOG
from app.schemas.user_schema import UserCreate, UserRead, UserUpdate
from app.services.user_services import UserServices
from app.services.user_services_dto import UserUpdateDTO

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "/",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Create a new user with the provided information.",
    response_description="Details of the created user",
    responses={
        201: {"description": "User created successfully"},
        400: {"description": "Invalid input data"},
    },
)
async def create_user_endpoint(
    user_service: Annotated[UserServices, Depends(get_user_service)],
    user: UserCreate,
) -> UserRead:
    """
    Create a new user with the provided information.
    """
    LOG.info("create_user_endpoint")
    LOG.debug("user_service: %s", user_service)
    LOG.debug("user: %s", user)

    user_entity = User(
        username=user.username,
        email=user.email,
        password_hash=get_password_hash(user.password.get_secret_value()),
        date_of_birth=user.date_of_birth,
        gender=user.gender,
    )
    try:
        created_user = await user_service.create_user(user_entity)
    except CannotSetIdException as err:
        LOG.error("Error creating user: %s", err)
        raise HTTPException(
            status_code=400, detail=f"Error creating user: {err}"
        )
    user_read = UserRead(**created_user.__dict__)
    LOG.info("user_read: %s", user_read)
    return user_read


@router.get(
    "/",
    response_model=list[UserRead],
    summary="Get all users",
    description="Retrieve a list of all users in the system.",
    response_description="List of users",
)
async def get_users_endpoint(
    user_service: Annotated[UserServices, Depends(get_user_service)],
) -> list[UserRead]:
    """
    Retrieve a list of all users in the system.
    """
    LOG.info("get_users_endpoint")
    users = await user_service.get_users()
    user_reads = [UserRead(**u.__dict__) for u in users]
    LOG.info("user_reads: %s", user_reads)
    return user_reads


@router.get(
    "/{id}",
    response_model=UserRead,
    summary="Get a user by ID",
    description="Retrieve a user by their unique ID.",
    response_description="Details of the user",
    responses={
        200: {"description": "User retrieved successfully"},
        404: {"description": "User not found"},
    },
)
async def get_user_by_id_endpoint(
    user_service: Annotated[UserServices, Depends(get_user_service)], id: int
) -> UserRead:
    """
    Retrieve a user by their unique ID.
    """
    LOG.info("get_user_by_id_endpoint: id=%s", id)
    user = await user_service.get_user_by_id(id)

    if not user:
        LOG.error("User with id %s not found", id)
        raise HTTPException(
            status_code=404, detail=f"User with id {id} not found"
        )

    user_read = UserRead(**user.__dict__)
    LOG.info("user_read: %s", user_read)
    return user_read


@router.put(
    "/{id}",
    response_model=UserRead,
    summary="Update an existing user",
    description="Update an existing user's information by their unique ID.",
    response_description="Details of the updated user",
    responses={
        200: {"description": "User updated successfully"},
        400: {"description": "Invalid input data"},
        404: {"description": "User not found"},
    },
)
async def update_user_endpoint(
    user_service: Annotated[UserServices, Depends(get_user_service)],
    id: int,
    user: UserUpdate,
) -> UserRead:
    """
    Update an existing user's information by their unique ID.

    - **username**: Unique username for the user
    - **email**: User's email address
    - **password**: User's password (will be hashed before storing)
    """
    LOG.info("update_user_endpoint")
    LOG.debug("id: %s", id)
    LOG.debug("user: %s", user)
    user_entity = User(
        username=user.username,
        email=user.email,
        password_hash=None,
        date_of_birth=user.date_of_birth,
        gender=user.gender,
    )
    user_update_dto = UserUpdateDTO(user=user_entity, password=user.password)

    try:
        updated_user = await user_service.update_user(id, user_update_dto)
    except CannotChangeIdException as err:
        LOG.error("Cannot change ID: %s", err)
        raise HTTPException(status_code=400, detail=str(err))
    except UserNotFoundException as err:
        LOG.error("User not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))

    user_read = UserRead(**updated_user.__dict__)
    LOG.info("user_read: %s", user_read)
    return user_read


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user",
    description="Delete a user by their unique ID.",
    responses={
        204: {"description": "User deleted successfully"},
        404: {"description": "User not found"},
    },
)
async def delete_user_endpoint(
    user_service: Annotated[UserServices, Depends(get_user_service)], id: int
) -> None:
    """
    Delete a user by their unique ID.
    """
    LOG.info("delete_user_endpoint")
    LOG.debug("id: %s", id)
    try:
        await user_service.delete_user(id)
    except UserNotFoundException as err:
        LOG.error("User not found: %s", err)
        raise HTTPException(status_code=404, detail=str(err))
    LOG.info("User deleted successfully")
