
from app.repos.rental import RentalRepo


class RentalService:
    def __init__(self, repo: RentalRepo):
        self.repo = repo

    async def list_rentals(
        self,
        user_id: int | None = None,
        is_staff: bool = False,
    ):
        return await self.repo.list(user_id, is_staff)

    async def list_rentals_by_bicycle(self, bicycle_id: int):
        return await self.repo.list_by_bicycle(bicycle_id)

    async def get_rental(
        self,
        rental_id: int,
        user_id: int | None = None,
        is_staff: bool = False,
    ):
        return await self.repo.get(rental_id, user_id, is_staff)

    async def create_rental(
        self,
        data: dict,
        idempotency_key: str,
    ):
        return await self.repo.create(data, idempotency_key)

    async def update_rental(
        self,
        rental_id: int,
        data: dict,
        user_id: int | None = None,
        is_staff: bool = False,
    ):
        return await self.repo.update(
            rental_id,
            data,
            user_id,
            is_staff,
        )

    async def delete_rental(
        self,
        rental_id: int,
        user_id: int | None = None,
        is_staff: bool = False,
    ) -> bool:
        return await self.repo.delete(
            rental_id,
            user_id,
            is_staff,
        )
