"""
Repository for managing body measurements in the database.
"""

from sqlalchemy import select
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
        stmt = select(BodyMeasurementsModel).where(
            BodyMeasurementsModel.id == id
        )
        query_result = await self.session.execute(stmt)
        query_element = query_result.scalar_one_or_none()

        if not query_element:
            raise ValueError(f"Body measurement with id {id} not found")

        for key, value in body_measurement.__dict__.items():
            if key == "id":
                continue
            if value is None:
                continue
            setattr(query_element, key, value)

        await self.session.commit()
        await self.session.refresh(query_element)

        return query_element.to_entity()

    async def delete_body_measurement(self, id: int) -> None:
        """
        Delete a body measurement by ID.
        """
        stmt = select(BodyMeasurementsModel).where(
            BodyMeasurementsModel.id == id
        )
        query_result = await self.session.execute(stmt)
        query_element = query_result.scalar_one_or_none()

        if not query_element:
            raise ValueError(f"Body measurement with id {id} not found")

        await self.session.delete(query_element)
        await self.session.commit()
