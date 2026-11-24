"""
Repository for managing body measurements in the database.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.body_measurements_model import BodyMeasurementsModel
from app.schemas.body_measurements_schema import (
    BodyMeasurementCreate,
    BodyMeasurementUpdate,
)


class BodyMeasurementsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_body_measurements(self) -> list[BodyMeasurementsModel]:
        """
        Get all body measurements.
        """
        stmt = select(BodyMeasurementsModel)
        query = await self.session.execute(stmt)
        result = query.scalars().all()

        return result

    async def get_body_measurement_by_id(
        self, id: int
    ) -> BodyMeasurementsModel | None:
        """
        Get a body measurement by ID.
        """
        stmt = select(BodyMeasurementsModel).where(
            BodyMeasurementsModel.id == id
        )
        query = await self.session.execute(stmt)
        result = query.scalar_one_or_none()

        return result

    async def get_body_measurement_by_user_id(
        self, id_user: int
    ) -> list[BodyMeasurementsModel]:
        """
        Get body measurements by user ID.
        """
        stmt = select(BodyMeasurementsModel).where(
            BodyMeasurementsModel.id_user == id_user
        )
        query = await self.session.execute(stmt)
        result = query.scalars().all()

        return result

    async def create_body_measurement(
        self, body_measurement: BodyMeasurementCreate
    ) -> BodyMeasurementsModel:
        """
        Create a new body measurement.
        """
        new_body_measurement = BodyMeasurementsModel(
            **body_measurement.model_dump(),
        )
        self.session.add(new_body_measurement)
        await self.session.commit()
        await self.session.refresh(new_body_measurement)

        return new_body_measurement

    async def update_body_measurement(
        self, id: int, body_measurement: BodyMeasurementUpdate
    ) -> BodyMeasurementsModel:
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

        for key, value in body_measurement.model_dump(
            exclude_unset=True, exclude_none=True
        ).items():
            setattr(query_element, key, value)

        await self.session.commit()
        await self.session.refresh(query_element)

        return query_element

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
