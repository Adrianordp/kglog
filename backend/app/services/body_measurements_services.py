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
from app.services.log import LOG


class BodyMeasurementsServices:
    def __init__(
        self,
        body_measurements_repository: BodyMeasurementsRepository,
        user_repository: UserRepository,
    ):
        LOG.info("__init__")
        LOG.debug(
            "body_measurements_repository: %s", body_measurements_repository
        )
        LOG.debug("user_repository: %s", user_repository)
        self.repository = body_measurements_repository
        self.user_repository = user_repository

    async def create_body_measurement(
        self, body_measurement: BodyMeasurements
    ) -> BodyMeasurements:
        LOG.info("create_body_measurement")
        LOG.debug("body_measurement: %s", body_measurement)
        if body_measurement.id:
            LOG.error("Attempt to set body measurement ID during creation")
            raise CannotSetIdException(
                "Body measurement ID cannot be set during creation"
            )
        if (
            body_measurement.id_user
            and not await self.user_repository.get_user_by_id(
                body_measurement.id_user
            )
        ):
            LOG.error("User with id %s not found", body_measurement.id_user)
            raise UserNotFoundException(
                f"User with id {body_measurement.id_user} does not exist"
            )
        return await self.repository.create_body_measurement(body_measurement)

    async def delete_body_measurement(self, id: int) -> None:
        LOG.info("delete_body_measurement")
        LOG.debug("id: %s", id)
        if not await self.repository.get_body_measurement_by_id(id):
            LOG.error("Body measurement with id %s not found", id)
            raise BodyMeasurementsNotFoundException(
                f"Body measurement with id {id} does not exist"
            )
        await self.repository.delete_body_measurement(id)

    async def get_body_measurement_by_id(
        self, id: int
    ) -> BodyMeasurements | None:
        LOG.info("get_body_measurement_by_id")
        LOG.debug("id: %s", id)
        return await self.repository.get_body_measurement_by_id(id)

    async def get_body_measurement_by_user_id(
        self, id_user: int
    ) -> list[BodyMeasurements] | None:
        LOG.info("get_body_measurement_by_user_id")
        LOG.debug("id_user: %s", id_user)
        if await self.user_repository.get_user_by_id(id_user) is None:
            LOG.error("User with id %s not found", id_user)
            raise UserNotFoundException(
                f"User with id {id_user} does not exist"
            )
        return await self.repository.get_body_measurement_by_user_id(id_user)

    async def get_body_measurements(self) -> list[BodyMeasurements]:
        LOG.info("get_body_measurements")
        return await self.repository.get_body_measurements()

    async def update_body_measurement(
        self, id: int, body_measurement: BodyMeasurements
    ) -> BodyMeasurements:
        LOG.info("update_body_measurement")
        LOG.debug("id: %s", id)
        LOG.debug("body_measurement: %s", body_measurement)
        if body_measurement.id and body_measurement.id != id:
            LOG.error("Attempt to change body measurement ID")
            raise CannotChangeIdException(
                "Body measurement ID cannot be changed"
            )
        body_measurement_db = await self.repository.get_body_measurement_by_id(
            id
        )
        if not body_measurement_db:
            LOG.error("Body measurement with id %s not found", id)
            raise BodyMeasurementsNotFoundException(
                f"Body measurement with id {id} does not exist"
            )
        if (
            body_measurement.id_user
            and body_measurement.id_user != body_measurement_db.id_user
        ):
            LOG.error("Attempt to change user ID for body measurement")
            raise CannotChangeIdException("User ID cannot be changed")
        return await self.repository.update_body_measurement(
            id, body_measurement
        )
