from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.repositories.user_repository import UserRepository
from app.services.user_services import UserServices


async def get_user_service(
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> UserServices:
    return UserServices(UserRepository(db))
