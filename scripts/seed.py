
import asyncio
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select

from app.core.database import SessionFactory, engine
from app.models.bicycle import Bicycle
from app.models.customer import Customer
from app.models.rental import Rental


async def main():
    async with SessionFactory() as session:
        async with session.begin():
            bicycle = await session.scalar(
                select(Bicycle).order_by(Bicycle.id).limit(1)
            )

            if bicycle is None:
                bicycle = Bicycle(
                    brand="Trek",
                    model="Test Bike",
                    year=2024,
                    price_per_day=10,
                    available_count=2000,
                    settings={},
                )
                session.add(bicycle)
                await session.flush()

            customer = await session.scalar(
                select(Customer).order_by(Customer.id).limit(1)
            )

            if customer is None:
                customer = Customer(
                    full_name="Test Customer",
                    email="seed-test@example.com",
                    phone="+48000000000",
                )
                session.add(customer)
                await session.flush()

            count = await session.scalar(
                select(func.count()).select_from(Rental)
            )
            count = count or 0

            missing = max(0, 2000 - count)

            now = datetime.now(timezone.utc)

            rentals = [
                Rental(
                    bicycle_id=bicycle.id,
                    customer_id=customer.id,
                    start_date=now - timedelta(days=i + 2),
                    end_date=now - timedelta(days=i + 1),
                )
                for i in range(count, count + missing)
            ]

            session.add_all(rentals)

            print(f"Было аренд: {count}")
            print(f"Добавлено аренд: {missing}")
            print(f"Итого будет аренд: {count + missing}")

    print("Заполнение базы завершено.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    finally:
        asyncio.run(engine.dispose())
