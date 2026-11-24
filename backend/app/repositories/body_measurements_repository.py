"""
Repository for managing body measurements in the database.
"""

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.body_measurements import BodyMeasurements
from app.models.body_measurements_model import BodyMeasurementsModel


class BodyMeasurementsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_body_measurements(self) -> list[BodyMeasurements]:
        """
        Get all body measurements.
        """
        stmt = select(BodyMeasurementsModel)
        query = await self.session.execute(stmt)
        result = query.scalars().all()

        return [r.to_entity() for r in result]

    async def get_body_measurement_by_id(
        self, id: int
    ) -> BodyMeasurements | None:
        """
        Get a body measurement by ID.
        """
        stmt = select(BodyMeasurementsModel).where(
            BodyMeasurementsModel.id == id
        )
        query = await self.session.execute(stmt)
        result = query.scalar_one_or_none()

        return result.to_entity() if result else None

    async def get_body_measurement_by_user_id(
        self, id_user: int
    ) -> list[BodyMeasurements] | None:
        """
        Get body measurements by user ID.
        """
        stmt = select(BodyMeasurementsModel).where(
            BodyMeasurementsModel.id_user == id_user
        )
        query = await self.session.execute(stmt)
        result = query.scalars().all()

        return [r.to_entity() for r in result] if result else None

    async def create_body_measurement(
        self, body_measurement: BodyMeasurements
    ) -> BodyMeasurements:
        """
        Create a new body measurement.
        """
        new_body_measurement = BodyMeasurementsModel(
            **body_measurement.__dict__,
        )
        self.session.add(new_body_measurement)
        await self.session.commit()
        await self.session.refresh(new_body_measurement)

        return new_body_measurement.to_entity()

    async def update_body_measurement(
        self, id: int, body_measurement: BodyMeasurements
    ) -> BodyMeasurements:
        """
        Update an existing body measurement.
        """
        stmt = (
            update(BodyMeasurementsModel)
            .where(BodyMeasurementsModel.id == id)
            .values(
                **{
                    k: v
                    for k, v in body_measurement.__dict__.items()
                    if k != "id" and v is not None
                }
            )
            .returning(BodyMeasurementsModel)
        )
        query = await self.session.execute(stmt)
        result = query.scalar_one_or_none()
        if not result:
            raise ValueError(f"Body measurement with id {id} not found")
        await self.session.commit()

        return result.to_entity()

    async def delete_body_measurement(self, id: int) -> None:
        """
        Delete a body measurement by ID.
        """
        stmt = delete(BodyMeasurementsModel).where(
            BodyMeasurementsModel.id == id
        )
        await self.session.execute(stmt)
        await self.session.commit()
