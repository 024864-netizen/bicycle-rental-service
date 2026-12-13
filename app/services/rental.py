
from app.repos.rental import RentalRepo


class RentalService:
    def __init__(self, repo: RentalRepo):
        self.repo = repo

    def list_rentals(self) -> list[dict]:
        return self.repo.list()

    def list_rentals_by_bicycle(self, bicycle_id: int) -> list[dict]:
        return self.repo.list_by_bicycle(bicycle_id)

    def get_rental(self, rental_id: int) -> dict | None:
        return self.repo.get(rental_id)

    def create_rental(self, data: dict, idempotency_key: str) -> dict:
        return self.repo.create(data, idempotency_key)

    def update_rental(self, rental_id: int, data: dict) -> dict | None:
        return self.repo.update(rental_id, data)

    def delete_rental(self, rental_id: int) -> bool:
        return self.repo.delete(rental_id)
