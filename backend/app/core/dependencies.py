from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.repositories.body_composition_repository import (
    BodyCompositionRepository,
)
from app.repositories.body_measurements_repository import (
    BodyMeasurementsRepository,
)
from app.repositories.user_repository import UserRepository
from app.services.body_composition_services import BodyCompositionServices
from app.services.body_measurements_services import BodyMeasurementsServices
from app.services.user_services import UserServices


async def get_user_service(
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> UserServices:
    return UserServices(UserRepository(db))


async def get_body_measurements_service(
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> BodyMeasurementsServices:
    return BodyMeasurementsServices(
        BodyMeasurementsRepository(db), UserRepository(db)
    )


async def get_body_composition_service(
    db: Annotated[AsyncSession, Depends(get_async_db)],
) -> BodyCompositionServices:
    return BodyCompositionServices(
        BodyCompositionRepository(db),
        UserRepository(db),
        BodyMeasurementsRepository(db),
    )
