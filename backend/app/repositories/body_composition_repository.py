"""
Repository for managing body composition in the database.
"""

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.body_composition import BodyComposition
from app.models.body_composition_model import BodyCompositionModel


class BodyCompositionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_body_composition(
        self, body_composition: BodyComposition
    ) -> BodyComposition:
        """
        Create a new body composition.
        """
        new_body_composition = BodyCompositionModel(**body_composition.__dict__)
        self.session.add(new_body_composition)
        await self.session.commit()
        await self.session.refresh(new_body_composition)

        return new_body_composition.to_entity()

    async def delete_body_composition(self, id: int) -> None:
        """
        Delete a body composition by ID.
        """
        stmt = delete(BodyCompositionModel).where(BodyCompositionModel.id == id)
        await self.session.execute(stmt)
        await self.session.commit()

    async def get_body_composition_by_id(
        self, id: int
    ) -> BodyComposition | None:
        """
        Get body composition by ID.
        """
        stmt = select(BodyCompositionModel).where(BodyCompositionModel.id == id)
        query = await self.session.execute(stmt)
        result = query.scalar_one_or_none()

        return result.to_entity() if result else None

    async def get_body_composition_by_user_id(
        self, id_user: int
    ) -> list[BodyComposition]:
        """
        Get body compositions by user ID.
        """
        stmt = (
            select(BodyCompositionModel)
            .where(BodyCompositionModel.id_user == id_user)
            .order_by(BodyCompositionModel.measure_date)
        )
        query = await self.session.execute(stmt)
        result = query.scalars().all()

        return [bc.to_entity() for bc in result]

    async def get_body_compositions(
        self,
    ) -> list[BodyComposition]:
        """
        Get all body compositions.
        """
        stmt = select(BodyCompositionModel).order_by(
            BodyCompositionModel.measure_date
        )
        query = await self.session.execute(stmt)
        result = query.scalars().all()

        return [bc.to_entity() for bc in result]

    async def update_body_composition(
        self, id: int, body_composition: BodyComposition
    ) -> BodyComposition:
        """
        Update an existing body composition.
        """
        stmt = (
            update(BodyCompositionModel)
            .where(BodyCompositionModel.id == id)
            .values(
                **{
                    k: v
                    for k, v in body_composition.__dict__.items()
                    if k != "id" and v is not None
                }
            )
            .returning(BodyCompositionModel)
        )
        query = await self.session.execute(stmt)
        result = query.scalar_one_or_none()
        if result is None:
            raise ValueError(f"Body composition with ID {id} not found")
        await self.session.commit()
        return result.to_entity()
