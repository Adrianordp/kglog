from app.core.exceptions import (
    CannotChangeIdException,
    CannotSetIdException,
    UserNotFoundException,
)
from app.core.security import get_password_hash
from app.entities.user import User
from app.repositories.user_repository import UserRepository
from app.services.log import LOG
from app.services.user_services_dto import UserUpdateDTO


class UserServices:
    def __init__(self, user_repository: UserRepository):
        LOG.info("__init___")
        LOG.debug("user_repository: %s", user_repository)
        self.repository = user_repository

    async def create_user(self, user: User) -> User:
        LOG.info("create_user")
        LOG.debug("user: %s", user)
        if user.id:
            raise CannotSetIdException("User ID cannot be set during creation")
        return await self.repository.create_user(user)

    async def delete_user(self, id: int) -> None:
        LOG.info("delete_user")
        LOG.debug("id: %s", id)
        if not await self.repository.get_user_by_id(id):
            LOG.error("User with id %s not found", id)
            raise UserNotFoundException(f"User with id {id} does not exist")
        return await self.repository.delete_user(id)

    async def get_user_by_id(self, id: int) -> User | None:
        LOG.info("get_user_by_id")
        LOG.debug("id: %s", id)
        return await self.repository.get_user_by_id(id)

    async def get_users(self) -> list[User]:
        LOG.info("get_users")
        return await self.repository.get_users()

    async def update_user(
        self,
        id: int,
        user_update_dto: UserUpdateDTO,
        get_password_hash_func=get_password_hash,
    ) -> User:
        LOG.info("update_user")
        LOG.debug("id: %s", id)
        LOG.debug("user_update_dto: %s", user_update_dto)
        user = user_update_dto.user
        password = user_update_dto.password
        if password:
            LOG.debug("updating password")
            user.password_hash = get_password_hash_func(
                password.get_secret_value()
            )
        return await self.update_user_db(id, user)

    async def update_user_db(self, id: int, user: User) -> User:
        LOG.info("update_user_db")
        LOG.debug("id: %s", id)
        LOG.debug("user: %s", user)
        if user.id and user.id != id:
            LOG.error("Attempt to change user ID")
            raise CannotChangeIdException("User ID cannot be changed")
        if not await self.repository.get_user_by_id(id):
            LOG.error("User with id %s not found", id)
            raise UserNotFoundException(f"User with id {id} does not exist")
        return await self.repository.update_user(id, user)
