
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.bicycle import Bicycle


class BicycleRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(
        self,
        brand: str | None = None,
        year: int | None = None,
        is_available: bool | None = None,
        sort: str = "brand",
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Bicycle], int]:
        query = select(Bicycle)

        if brand is not None:
            query = query.where(Bicycle.brand.ilike(f"%{brand}%"))

        if year is not None:
            query = query.where(Bicycle.year == year)

        if is_available is not None:
            if is_available:
                query = query.where(Bicycle.available_count > 0)
            else:
                query = query.where(Bicycle.available_count == 0)

        total_query = select(func.count()).select_from(query.subquery())
        total = await self.session.scalar(total_query)

        sort_field = sort.lstrip("-")
        allowed_sort_fields = {"brand", "model", "year", "price_per_day"}
        if sort_field not in allowed_sort_fields:
            sort_field = "brand"

        column = getattr(Bicycle, sort_field)
        query = query.order_by(
            column.desc() if sort.startswith("-") else column.asc(),
            Bicycle.id,
        )

        query = query.offset(offset).limit(limit)
        result = await self.session.scalars(query)

        return list(result.all()), total or 0

    async def get(self, bicycle_id: int) -> Bicycle | None:
        return await self.session.get(Bicycle, bicycle_id)


    async def create(self, data: dict) -> Bicycle:
        query = select(Bicycle).where(
            func.lower(Bicycle.brand) == data["brand"].lower(),
            func.lower(Bicycle.model) == data["model"].lower(),
            Bicycle.year == data["year"],
        )
        existing = await self.session.scalar(query)

        if existing:
            raise ValueError(
                "Велосипед із такою маркою, моделлю та роком уже існує"
            )

        bicycle_data = data.copy()

        if "is_available" in bicycle_data:
            bicycle_data["available_count"] = (
                1 if bicycle_data.pop("is_available") else 0
            )

        bicycle_data.setdefault("settings", {})

        bicycle = Bicycle(**bicycle_data)
        self.session.add(bicycle)
        await self.session.flush()
        return bicycle


    async def update(
        self,
        bicycle_id: int,
        data: dict,
    ) -> Bicycle | None:
        bicycle = await self.get(bicycle_id)
        if bicycle is None:
            return None

        update_data = data.copy()

        if "is_available" in update_data:
            update_data["available_count"] = (
                1 if update_data.pop("is_available") else 0
            )

        for key, value in update_data.items():
            setattr(bicycle, key, value)

        await self.session.flush()
        return bicycle

    async def delete(self, bicycle_id: int) -> bool:
        bicycle = await self.get(bicycle_id)
        if bicycle is None:
            return False

        await self.session.delete(bicycle)
        await self.session.flush()
        return True
