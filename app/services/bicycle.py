
from app.repos.bicycle import BicycleRepo


class BicycleService:
    def __init__(self, repo: BicycleRepo):
        self.repo = repo

    def list_bicycles(
        self,
        brand: str | None = None,
        year: int | None = None,
        is_available: bool | None = None,
        sort: str = "brand",
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        return self.repo.list(
            brand=brand,
            year=year,
            is_available=is_available,
            sort=sort,
            limit=limit,
            offset=offset,
        )

    def get_bicycle(self, bicycle_id: int) -> dict | None:
        return self.repo.get(bicycle_id)

    def create_bicycle(self, data: dict) -> dict:
        return self.repo.create(data)

    def update_bicycle(self, bicycle_id: int, data: dict) -> dict | None:
        return self.repo.update(bicycle_id, data)

    def delete_bicycle(self, bicycle_id: int) -> bool:
        return self.repo.delete(bicycle_id)
