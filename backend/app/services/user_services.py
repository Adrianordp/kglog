from app.core.exceptions import (
    CannotChangeIdException,
    CannotSetIdException,
    UserNotFoundException,
)
from app.core.security import get_password_hash
from app.entities.user import User
from app.repositories.user_repository import UserRepository
from app.services.user_services_dto import UserUpdateDTO


class UserServices:
    def __init__(self, user_repository: UserRepository):
        self.repository = user_repository

    async def create_user(self, user: User) -> User:
        if user.id:
            raise CannotSetIdException("User ID cannot be set during creation")
        return await self.repository.create_user(user)

    async def delete_user(self, id: int) -> None:
        if not await self.repository.get_user_by_id(id):
            raise UserNotFoundException(f"User with id {id} does not exist")
        return await self.repository.delete_user(id)

    async def get_user_by_id(self, id: int) -> User | None:
        return await self.repository.get_user_by_id(id)

    async def get_users(self) -> list[User]:
        return await self.repository.get_users()

    async def update_user(
        self,
        id: int,
        user_update_dto: UserUpdateDTO,
        get_password_hash_func=get_password_hash,
    ) -> User:
        user = user_update_dto.user
        password = user_update_dto.password
        if password:
            user.password_hash = get_password_hash_func(
                password.get_secret_value()
            )
        return await self.update_user_db(id, user)

    async def update_user_db(self, id: int, user: User) -> User:
        if user.id and user.id != id:
            raise CannotChangeIdException("User ID cannot be changed")
        if not await self.repository.get_user_by_id(id):
            raise UserNotFoundException(f"User with id {id} does not exist")
        return await self.repository.update_user(id, user)
