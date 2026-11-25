from dataclasses import replace
from unittest.mock import AsyncMock, MagicMock

import pytest
from pydantic.types import SecretStr

from app.core.exceptions import (
    CannotChangeIdException,
    CannotSetIdException,
    UserNotFoundException,
)
from app.entities.user import User
from app.services.user_services import UserServices
from app.services.user_services_dto import UserUpdateDTO


@pytest.mark.asyncio
async def test_create_user_service(user: User, user_repository_mock: AsyncMock):
    expected_user = replace(user)
    expected_user.id = 1
    user_repository_mock.create_user.return_value = expected_user
    user_services = UserServices(user_repository_mock)
    created_user = await user_services.create_user(user)
    user_repository_mock.create_user.assert_called_once()
    assert created_user == expected_user


@pytest.mark.asyncio
async def test_create_user_cannot_set_id(
    user: User, user_repository_mock: AsyncMock
):
    user_in = replace(user)
    user_in.id = 1
    user_repository_mock.create_user.return_value = user_in
    user_services = UserServices(user_repository_mock)

    user_to_create = replace(user)
    user_to_create.id = 999  # Attempt to set the ID manually

    with pytest.raises(CannotSetIdException):
        await user_services.create_user(user_to_create)


@pytest.mark.asyncio
async def test_delete_user_success(user: User, user_repository_mock: AsyncMock):
    user_in = replace(user)
    user_in.id = 1
    user_repository_mock.get_user_by_id.return_value = user_in
    user_services = UserServices(user_repository_mock)

    await user_services.delete_user(user_in.id)

    user_repository_mock.delete_user.assert_called_once_with(user_in.id)


@pytest.mark.asyncio
async def test_delete_user_not_found(
    user: User, user_repository_mock: AsyncMock
):
    user_in = replace(user)
    user_in.id = 1
    user_repository_mock.get_user_by_id.return_value = None
    user_services = UserServices(user_repository_mock)

    with pytest.raises(UserNotFoundException):
        await user_services.delete_user(user_in.id)


@pytest.mark.asyncio
async def test_get_user_by_id(user: User, user_repository_mock: AsyncMock):
    user_in = replace(user)
    user_in.id = 1
    user_repository_mock.get_user_by_id.return_value = user_in
    user_services = UserServices(user_repository_mock)

    retrieved_user = await user_services.get_user_by_id(user_in.id)

    user_repository_mock.get_user_by_id.assert_called_once_with(user_in.id)
    assert retrieved_user == user_in


@pytest.mark.asyncio
async def test_get_users(user: User, user_repository_mock: AsyncMock):
    user_in = replace(user)
    user_in.id = 1
    user_repository_mock.get_users.return_value = [user_in]
    user_services = UserServices(user_repository_mock)

    users = await user_services.get_users()

    user_repository_mock.get_users.assert_called_once()
    assert users == [user_in]


@pytest.mark.asyncio
async def test_update_user(user: User, user_repository_mock: AsyncMock):
    user_in = replace(user)
    user_in.id = 1

    user_update = User(email="newemail@example.com")

    user_out = replace(user)
    user_out.id = user_in.id
    user_out.email = user_update.email

    user_repository_mock.update_user.return_value = user_out

    user_services = UserServices(user_repository_mock)
    update_dto = UserUpdateDTO(user=user_update, password=None)

    updated_user = await user_services.update_user(user_in.id, update_dto)

    user_repository_mock.update_user.assert_called_once()
    assert updated_user.username == user_in.username
    assert updated_user.email == user_update.email


@pytest.mark.asyncio
async def test_update_user_password(
    user: User, user_repository_mock: AsyncMock
):
    user_in = replace(user)
    user_in.id = 1

    user_update = User()
    new_password = SecretStr("newpassword")

    get_password_hash_func = MagicMock()
    get_password_hash_func.return_value = "hashed_newpassword"

    user_repository_mock.update_user.return_value = replace(
        user_in, password_hash="hashed_newpassword"
    )

    user_services = UserServices(user_repository_mock)
    update_dto = UserUpdateDTO(user=user_update, password=new_password)

    updated_user = await user_services.update_user(
        user_in.id, update_dto, get_password_hash_func=get_password_hash_func
    )

    user_repository_mock.update_user.assert_called_with(
        user_in.id, replace(user_update, password_hash="hashed_newpassword")
    )
    assert updated_user.username == user_in.username
    assert updated_user.password_hash == "hashed_newpassword"


@pytest.mark.asyncio
async def test_update_user_not_found(
    user: User, user_repository_mock: AsyncMock
):
    user_in = replace(user)
    user_in.id = 1
    user_repository_mock.get_user_by_id.return_value = None
    user_services = UserServices(user_repository_mock)

    update_dto = UserUpdateDTO(user=User(), password=None)

    with pytest.raises(UserNotFoundException):
        await user_services.update_user(user_in.id, update_dto)


@pytest.mark.asyncio
async def test_update_user_cannot_change_id(
    user: User, user_repository_mock: AsyncMock
):
    user_in = replace(user)
    user_in.id = 1
    user_repository_mock.update_user.return_value = user_in
    user_services = UserServices(user_repository_mock)

    user_update = replace(user)
    user_update.id = 999  # Attempt to change the ID manually

    update_dto = UserUpdateDTO(user=user_update, password=None)

    with pytest.raises(CannotChangeIdException):
        await user_services.update_user(user_in.id, update_dto)
