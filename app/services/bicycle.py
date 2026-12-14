
from app.repos.bicycle import BicycleRepo


class BicycleService:
    def __init__(self, repo: BicycleRepo):
        self.repo = repo

    async def list_bicycles(
        self,
        brand: str | None = None,
        year: int | None = None,
        is_available: bool | None = None,
        sort: str = "brand",
        limit: int = 20,
        offset: int = 0,
    ):
        return await self.repo.list(
            brand=brand,
            year=year,
            is_available=is_available,
            sort=sort,
            limit=limit,
            offset=offset,
        )

    async def get_bicycle(self, bicycle_id: int):
        return await self.repo.get(bicycle_id)

    async def create_bicycle(self, data: dict):
        return await self.repo.create(data)

    async def update_bicycle(self, bicycle_id: int, data: dict):
        return await self.repo.update(bicycle_id, data)

    async def delete_bicycle(self, bicycle_id: int) -> bool:
        return await self.repo.delete(bicycle_id)
