
from app.repos import store


class BicycleRepo:
    def list(
        self,
        brand: str | None = None,
        year: int | None = None,
        is_available: bool | None = None,
        sort: str = "brand",
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        items = list(store.bicycles.values())

        if brand is not None:
            items = [
                item for item in items
                if brand.lower() in item["brand"].lower()
            ]

        if year is not None:
            items = [item for item in items if item["year"] == year]

        if is_available is not None:
            items = [
                item for item in items
                if item["is_available"] == is_available
            ]

        total = len(items)

        field = sort.lstrip("-")
        reverse = sort.startswith("-")

        items.sort(
            key=lambda item: (item[field], item["id"]),
            reverse=reverse,
        )

        return items[offset:offset + limit], total

    def get(self, bicycle_id: int) -> dict | None:
        return store.bicycles.get(bicycle_id)


    def create(self, data: dict) -> dict:
        for bicycle in store.bicycles.values():
            if (
                bicycle["brand"].lower() == data["brand"].lower()
                and bicycle["model"].lower() == data["model"].lower()
                and bicycle["year"] == data["year"]
            ):
                raise ValueError("Велосипед із такою маркою, моделлю та роком уже існує")

        store.counters["bicycle"] += 1
        item = {"id": store.counters["bicycle"], **data}
        store.bicycles[item["id"]] = item
        return item


    def update(self, bicycle_id: int, data: dict) -> dict | None:
        item = self.get(bicycle_id)
        if item is None:
            return None
        item.update(data)
        return item

    def delete(self, bicycle_id: int) -> bool:
        store.bicycles.pop(bicycle_id, None)
        return True