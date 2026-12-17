# Спільне сховище даних у пам'яті процесу.

bicycles: dict[int, dict] = {}
customers: dict[int, dict] = {}
rentals: dict[int, dict] = {}

# Ключ ідемпотентності -> ID створеної оренди.
idempotency_keys: dict[str, int] = {}
rental_id_counter = 0

counters = {
    "bicycle": 0,
    "customer": 0,
    "rental": 0,
}