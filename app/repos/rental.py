from __future__ import annotations
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.bicycle import Bicycle
from app.models.rental import Rental


class RentalRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[Rental]:
        result = await self.session.scalars(
            select(Rental).order_by(Rental.id)
        )
        return list(result.all())

    async def list_by_bicycle(self, bicycle_id: int) -> list[Rental]:
        result = await self.session.scalars(
            select(Rental)
            .where(Rental.bicycle_id == bicycle_id)
            .order_by(Rental.start_date)
        )
        return list(result.all())

    async def get(self, rental_id: int) -> Rental | None:
        return await self.session.get(Rental, rental_id)

    async def create(self, data: dict, idempotency_key: str) -> Rental:
        # Проверяем доступность велосипеда.
        bicycle_id = data["bicycle_id"]

        result = await self.session.execute(
            update(Bicycle)
            .where(
                Bicycle.id == bicycle_id,
                Bicycle.available_count > 0,
            )
            .values(available_count=Bicycle.available_count - 1)
            .returning(Bicycle.id)
        )

        if result.scalar_one_or_none() is None:
            raise ValueError("Немає доступних велосипедів")

        rental = Rental(**data)
        self.session.add(rental)
        await self.session.flush()

        return rental

    async def update(
        self,
        rental_id: int,
        data: dict,
    ) -> Rental | None:
        rental = await self.get(rental_id)
        if rental is None:
            return None

        # При завершении аренды возвращаем велосипед.
        if (
            "end_date" in data
            and rental.end_date is None
            and data["end_date"] is not None
        ):
            await self.session.execute(
                update(Bicycle)
                .where(Bicycle.id == rental.bicycle_id)
                .values(available_count=Bicycle.available_count + 1)
            )

        for key, value in data.items():
            setattr(rental, key, value)

        await self.session.flush()
        return rental

    async def delete(self, rental_id: int) -> bool:
        rental = await self.get(rental_id)
        if rental is None:
            return False

        if rental.end_date is None:
            await self.session.execute(
                update(Bicycle)
                .where(Bicycle.id == rental.bicycle_id)
                .values(available_count=Bicycle.available_count + 1)
            )

        await self.session.delete(rental)
        await self.session.flush()
        return True
