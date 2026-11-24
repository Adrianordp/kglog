from app.entities.user import User
from app.repositories.user_repository import UserRepository


class UserServices:
    def __init__(self, user_repository: UserRepository):
        self.repository = user_repository

    async def create_user(self, user: User) -> User:
        if user.id:
            raise ValueError("User ID cannot be set during creation")
        return await self.repository.create_user(user)

    async def delete_user(self, id: int) -> None:
        if not await self.repository.get_user_by_id(id):
            raise ValueError(f"User with id {id} does not exist")
        return await self.repository.delete_user(id)

    async def get_user_by_id(self, id: int) -> User | None:
        return await self.repository.get_user_by_id(id)

    async def get_users(self) -> list[User]:
        return await self.repository.get_users()

    async def update_user(self, id: int, user: User) -> User:
        if user.id and user.id != id:
            raise ValueError("User ID cannot be changed")
        if not await self.repository.get_user_by_id(id):
            raise ValueError(f"User with id {id} does not exist")
        return await self.repository.update_user(id, user)
