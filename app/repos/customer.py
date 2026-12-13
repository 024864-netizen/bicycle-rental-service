
from app.repos import store


class CustomerRepo:
    def list(self, limit: int = 20, offset: int = 0) -> list[dict]:
        items = list(store.customers.values())
        return items[offset:offset + limit]

    def get(self, customer_id: int) -> dict | None:
        return store.customers.get(customer_id)

    def create(self, data: dict) -> dict:
        store.counters["customer"] += 1
        item = {"id": store.counters["customer"], **data}
        store.customers[item["id"]] = item
        return item

    def update(self, customer_id: int, data: dict) -> dict | None:
        item = self.get(customer_id)
        if item is None:
            return None
        item.update(data)
        return item

    def delete(self, customer_id: int) -> bool:
        if customer_id not in store.customers:
            return False

        has_rentals = any(
            rental["customer_id"] == customer_id
            for rental in store.rentals.values()
        )

        if has_rentals:
            raise ValueError(
                "Неможливо видалити клієнта, який має оренди"
            )

        del store.customers[customer_id]
        return True
