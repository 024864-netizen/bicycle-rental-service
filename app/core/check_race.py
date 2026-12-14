import asyncio
from datetime import datetime, timezone

import httpx
from sqlalchemy import select, update

from app.core.config import settings
from app.core.database import SessionFactory
from app.models.bicycle import Bicycle


BASE_URL = "http://127.0.0.1:8001"
BICYCLE_ID = 3
CUSTOMER_ID = 1


async def prepare_bicycle():
    async with SessionFactory() as session:
        async with session.begin():
            await session.execute(
                update(Bicycle)
                .where(Bicycle.id == BICYCLE_ID)
                .values(available_count=1)
            )


async def send_rental(client, number):
    payload = {
        "bicycle_id": BICYCLE_ID,
        "customer_id": CUSTOMER_ID,
        "start_date": datetime.now(timezone.utc).isoformat(),
        "end_date": None,
    }

    response = await client.post(
        f"{BASE_URL}/api/v1/rentals/",
        json=payload,
        headers={
            "x-api-key": settings.api_key,
            "Idempotency-Key": f"race-test-{number}",
        },
    )

    return response.status_code, response.text


async def main():
    await prepare_bicycle()

    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(
            send_rental(client, 1),
            send_rental(client, 2),
        )

    print("Результаты двух одновременных запросов:")
    for status, body in results:
        print(f"HTTP {status}: {body}")

    async with SessionFactory() as session:
        bicycle = await session.get(Bicycle, BICYCLE_ID)
        print(
            "Остаток велосипедов:",
            bicycle.available_count,
        )


if __name__ == "__main__":
    asyncio.run(main())