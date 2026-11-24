from app.core.exceptions import (
    BodyMeasurementsNotFoundException,
    CannotChangeIdException,
    CannotSetIdException,
    UserNotFoundException,
)
from app.entities.body_measurements import BodyMeasurements
from app.repositories.body_measurements_repository import (
    BodyMeasurementsRepository,
)
from app.repositories.user_repository import UserRepository


class BodyMeasurementsServices:
    def __init__(
        self,
        body_measurements_repository: BodyMeasurementsRepository,
        user_repository: UserRepository,
    ):
        self.repository = body_measurements_repository
        self.user_repository = user_repository

    async def create_body_measurement(
        self, body_measurement: BodyMeasurements
    ) -> BodyMeasurements:
        if body_measurement.id:
            raise CannotSetIdException(
                "Body measurement ID cannot be set during creation"
            )
        if (
            body_measurement.id_user
            and not await self.user_repository.get_user_by_id(
                body_measurement.id_user
            )
        ):
            raise UserNotFoundException(
                f"User with id {body_measurement.id_user} does not exist"
            )
        return await self.repository.create_body_measurement(body_measurement)

    async def delete_body_measurement(self, id: int) -> None:
        if not await self.repository.get_body_measurement_by_id(id):
            raise BodyMeasurementsNotFoundException(
                f"Body measurement with id {id} does not exist"
            )
        return await self.repository.delete_body_measurement(id)

    async def get_body_measurement_by_id(
        self, id: int
    ) -> BodyMeasurements | None:
        return await self.repository.get_body_measurement_by_id(id)

    async def get_body_measurement_by_user_id(
        self, id_user: int
    ) -> list[BodyMeasurements] | None:
        if not await self.user_repository.get_user_by_id(id_user):
            raise UserNotFoundException(
                f"User with id {id_user} does not exist"
            )
        return await self.repository.get_body_measurement_by_user_id(id_user)

    async def get_body_measurements(self) -> list[BodyMeasurements]:
        return await self.repository.get_body_measurements()

    async def update_body_measurement(
        self, id: int, body_measurement: BodyMeasurements
    ) -> BodyMeasurements:
        if body_measurement.id and body_measurement.id != id:
            raise CannotChangeIdException(
                "Body measurement ID cannot be changed"
            )
        body_measurement_db = await self.repository.get_body_measurement_by_id(
            id
        )
        if not body_measurement_db:
            raise BodyMeasurementsNotFoundException(
                f"Body measurement with id {id} does not exist"
            )
        if (
            body_measurement.id_user
            and body_measurement.id_user != body_measurement_db.id_user
        ):
            raise CannotChangeIdException("User ID cannot be changed")
        return await self.repository.update_body_measurement(
            id, body_measurement
        )
