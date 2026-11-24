"""
Repository for managing users in the database.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.user_model import UserModel
from app.schemas.user_schema import UserCreate, UserUpdate


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_users(self) -> list[UserModel]:
        """
        Get all users.
        """
        stmt = select(UserModel)
        query = await self.session.execute(stmt)
        result = query.scalars().all()

        return result

    async def get_user_by_id(self, id: int) -> UserModel | None:
        """
        Get a user by ID.
        """
        stmt = select(UserModel).where(UserModel.id == id)
        query = await self.session.execute(stmt)
        result = query.scalar_one_or_none()

        return result

    async def create_user(self, user: UserCreate) -> UserModel:
        """
        Create a new user.
        """
        user_data = user.model_dump(exclude={"password"})
        user_data["password_hash"] = get_password_hash(
            user.password.get_secret_value()
        )
        new_user = UserModel(**user_data)
        self.session.add(new_user)
        await self.session.commit()
        await self.session.refresh(new_user)

        return new_user

    async def update_user(self, id: int, user: UserUpdate) -> UserModel:
        """
        Update an existing user.
        """
        stmt = select(UserModel).where(UserModel.id == id)
        query = await self.session.execute(stmt)
        query_element = query.scalar_one_or_none()

        if not query_element:
            raise ValueError(f"User with id {id} not found")

        update_data = user.model_dump(
            exclude={"password"}, exclude_unset=True, exclude_none=True
        )
        if user.password is not None:
            update_data["password_hash"] = get_password_hash(
                user.password.get_secret_value()
            )
        for key, value in update_data.items():
            setattr(query_element, key, value)

        await self.session.commit()
        await self.session.refresh(query_element)

        return query_element

    async def delete_user(self, id: int) -> None:
        """
        Delete a user by ID.
        """
        stmt = select(UserModel).where(UserModel.id == id)
        query = await self.session.execute(stmt)
        query_element = query.scalar_one_or_none()

        if not query_element:
            raise ValueError(f"User with id {id} not found")

        await self.session.delete(query_element)
        await self.session.commit()
