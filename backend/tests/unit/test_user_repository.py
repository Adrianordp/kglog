from datetime import date

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import Gender


@pytest.mark.asyncio
async def test_repo_create_user(async_session: AsyncSession):
    create_data = User(
        username="Test User",
        email="testuser@example.com",
        password_hash="a_secure_password",
        date_of_birth=date.fromisoformat("1990-01-01"),
        gender=Gender.MALE,
    )

    created_user = await UserRepository(async_session).create_user(create_data)

    assert created_user.id is not None
    assert created_user.username == "Test User"
    assert created_user.email == "testuser@example.com"
    assert created_user.password_hash == "a_secure_password"
    assert created_user.date_of_birth == date.fromisoformat("1990-01-01")
    assert created_user.gender == Gender.MALE


@pytest.mark.asyncio
async def test_repo_get_all_users(async_session: AsyncSession):
    create_data = User(
        username="Test User",
        email="testuser@example.com",
        password_hash="random_hash",
        date_of_birth=date.fromisoformat("1990-01-01"),
        gender=Gender.MALE,
    )
    await UserRepository(async_session).create_user(create_data)

    users = await UserRepository(async_session).get_users()

    assert len(users) == 1


@pytest.mark.asyncio
async def test_repo_get_user_by_id(async_session: AsyncSession):
    create_data = User(
        username="Test User",
        email="testuser@example.com",
        password_hash="random_hash",
        date_of_birth=date.fromisoformat("1990-01-01"),
        gender=Gender.MALE,
    )
    created_user = await UserRepository(async_session).create_user(create_data)
    assert created_user.id is not None

    user = await UserRepository(async_session).get_user_by_id(created_user.id)

    assert user is not None
    assert user.id == created_user.id


@pytest.mark.asyncio
async def test_repo_update_user(async_session: AsyncSession):
    create_data = User(
        username="Test User",
        email="testuser@example.com",
        password_hash="random_hash",
        date_of_birth=date.fromisoformat("1990-01-01"),
        gender=Gender.MALE,
    )
    created_user = await UserRepository(async_session).create_user(create_data)

    assert created_user.id is not None

    old_password_hash = created_user.password_hash

    update_data = User(
        username="Updated User",
        email="updateduser@example.com",
        password_hash="new_random_hash",
        date_of_birth=date.fromisoformat("1991-01-01"),
        gender=Gender.FEMALE,
    )

    updated_user = await UserRepository(async_session).update_user(
        id=created_user.id, user=update_data
    )

    assert updated_user.id == created_user.id
    assert updated_user.username == "Updated User"
    assert updated_user.email == "updateduser@example.com"
    assert updated_user.password_hash == "new_random_hash"
    assert old_password_hash != updated_user.password_hash
    assert updated_user.date_of_birth == date.fromisoformat("1991-01-01")
    assert updated_user.gender == Gender.FEMALE


@pytest.mark.asyncio
async def test_repo_delete_user(async_session: AsyncSession):
    create_data = User(
        username="Test User",
        email="testuser@example.com",
        password_hash="random_hash",
        date_of_birth=date.fromisoformat("1990-01-01"),
        gender=Gender.MALE,
    )
    created_user = await UserRepository(async_session).create_user(create_data)
    assert created_user.id is not None

    await UserRepository(async_session).delete_user(created_user.id)

    user = await UserRepository(async_session).get_user_by_id(created_user.id)
    assert user is None
