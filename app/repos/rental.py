from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.bicycle import Bicycle
from app.models.rental import Rental


_idempotency_records: dict[str, tuple[dict, int]] = {}
_deleted_rentals: dict[int, int] = {}


class RentalRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(
        self,
        user_id: int | None = None,
        is_staff: bool = False,
    ) -> list[Rental]:
        query = select(Rental)

        if not is_staff:
            query = query.where(Rental.user_id == user_id)

        result = await self.session.scalars(query.order_by(Rental.id))
        return list(result.all())

    async def list_by_bicycle(self, bicycle_id: int) -> list[Rental]:
        result = await self.session.scalars(
            select(Rental)
            .where(Rental.bicycle_id == bicycle_id)
            .order_by(Rental.start_date)
        )
        return list(result.all())

    async def get(
        self,
        rental_id: int,
        user_id: int | None = None,
        is_staff: bool = False,
    ) -> Rental | None:
        query = select(Rental).where(Rental.id == rental_id)

        if not is_staff:
            query = query.where(Rental.user_id == user_id)

        result = await self.session.scalars(query)
        return result.one_or_none()

    async def create(self, data: dict, idempotency_key: str) -> Rental:
        previous = _idempotency_records.get(idempotency_key)

        if previous is not None:
            previous_data, previous_id = previous

            if previous_data != data:
                raise ValueError(
                    "Idempotency key was already used with different data"
                )

            existing_rental = await self.session.get(Rental, previous_id)

            if existing_rental is not None:
                return existing_rental

            raise ValueError("Previous idempotent request is no longer available")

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
            raise ValueError("No available bicycles")

        rental = Rental(**data)
        self.session.add(rental)
        await self.session.flush()

        _idempotency_records[idempotency_key] = (
            data.copy(),
            rental.id,
        )

        return rental

    async def update(
        self,
        rental_id: int,
        data: dict,
        user_id: int | None = None,
        is_staff: bool = False,
    ) -> Rental | None:
        rental = await self.get(rental_id, user_id, is_staff)

        if rental is None:
            return None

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

    async def delete(
        self,
        rental_id: int,
        user_id: int | None = None,
        is_staff: bool = False,
    ) -> bool:
        rental = await self.get(rental_id, user_id, is_staff)

        if rental is None:
            deleted_by = _deleted_rentals.get(rental_id)

            if deleted_by is not None and (
                is_staff or deleted_by == user_id
            ):
                return True

            return False

        owner_id = rental.user_id

        if rental.end_date is None:
            await self.session.execute(
                update(Bicycle)
                .where(Bicycle.id == rental.bicycle_id)
                .values(available_count=Bicycle.available_count + 1)
            )

        await self.session.delete(rental)
        await self.session.flush()

        _deleted_rentals[rental_id] = owner_id

        return True
