from __future__ import annotations
from app.repos import store


class RentalRepo:
    def list(self) -> list[dict]:
        return list(store.rentals.values())

    def list_by_bicycle(self, bicycle_id: int) -> list[dict]:
        return [
            rental
            for rental in store.rentals.values()
            if rental["bicycle_id"] == bicycle_id
        ]
    def get(self, rental_id: int) -> dict | None:
        return store.rentals.get(rental_id)

    def create(self, data: dict, idempotency_key: str) -> dict:
        existing_id = store.idempotency_keys.get(idempotency_key)

        if existing_id is not None:
            existing = store.rentals.get(existing_id)

            if existing is not None:
                if any(existing.get(key) != value for key, value in data.items()):
                    raise ValueError("Idempotency-Key already used with different data")
                return existing

            store.idempotency_keys.pop(idempotency_key, None)

        store.rental_id_counter += 1
        item = {"id": store.rental_id_counter, **data}
        store.rentals[item["id"]] = item
        store.idempotency_keys[idempotency_key] = item["id"]
        return item

    def update(self, rental_id: int, data: dict) -> dict | None:
        item = self.get(rental_id)
        if item is None:
            return None
        item.update(data)
        return item


    def delete(self, rental_id: int) -> bool:
        store.rentals.pop(rental_id, None)
        return True