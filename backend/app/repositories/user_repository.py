"""
Repository for managing users in the database.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.user import User
from app.models.user_model import UserModel


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_users(self) -> list[User]:
        """
        Get all users.
        """
        stmt = select(UserModel)
        query = await self.session.execute(stmt)
        result = query.scalars().all()

        return [user.to_entity() for user in result]

    async def get_user_by_id(self, id: int) -> User | None:
        """
        Get a user by ID.
        """
        stmt = select(UserModel).where(UserModel.id == id)
        query = await self.session.execute(stmt)
        result = query.scalar_one_or_none()

        return result.to_entity() if result else None

    async def create_user(self, user: User) -> User:
        """
        Create a new user.
        """
        new_user = UserModel.from_entity(user)
        self.session.add(new_user)
        await self.session.commit()
        await self.session.refresh(new_user)

        return new_user.to_entity()

    async def update_user(self, id: int, user: User) -> User:
        """
        Update an existing user.
        """
        stmt = select(UserModel).where(UserModel.id == id)
        query = await self.session.execute(stmt)
        query_element = query.scalar_one_or_none()

        if not query_element:
            raise ValueError(f"User with id {id} not found")

        for key, value in user.__dict__.items():
            if key == "id":
                continue
            if value is None:
                continue
            setattr(query_element, key, value)

        await self.session.commit()
        await self.session.refresh(query_element)

        return query_element.to_entity()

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
