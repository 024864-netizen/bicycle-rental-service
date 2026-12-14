import asyncio

from sqlalchemy import event, select
from sqlalchemy.orm import selectinload

from app.core.database import SessionFactory, engine
from app.models.customer import Customer
from app.models.rental import Rental

query_count = 0


def count_queries(
    conn, cursor, statement, parameters, context, executemany
):
    global query_count
    query_count += 1


async def main():
    global query_count

    event.listen(engine.sync_engine, "before_cursor_execute", count_queries)

    try:
        # Подготавливаем 50 клиентов для сравнения
        async with SessionFactory() as session:
            async with session.begin():
                customers = (
                    await session.scalars(select(Customer).limit(50))
                ).all()

                existing_emails = {customer.email for customer in customers}

                for i in range(50):
                    email = f"nplusone_test_{i}@example.com"
                    if email not in existing_emails:
                        session.add(
                            Customer(
                                full_name=f"Test Customer {i}",
                                email=email,
                                phone=f"+4800000{i:04d}",
                            )
                        )

        # Вариант 1: N+1 — отдельный запрос аренд для каждого клиента
        query_count = 0
        async with SessionFactory() as session:
            customers = (
                await session.scalars(select(Customer).limit(50))
            ).all()

            for customer in customers:
                await session.scalars(
                    select(Rental).where(Rental.customer_id == customer.id)
                )

        n_plus_one_count = query_count

        # Вариант 2: оптимизация через selectinload
        query_count = 0
        async with SessionFactory() as session:
            customers = (
                await session.scalars(
                    select(Customer)
                    .options(selectinload(Customer.rentals))
                    .limit(50)
                )
            ).all()

            for customer in customers:
                _ = customer.rentals

        optimized_count = query_count

        print(f"Клиентов проверено: {len(customers)}")
        print(f"SQL-запросов до оптимизации: {n_plus_one_count}")
        print(f"SQL-запросов после оптимизации: {optimized_count}")

    finally:
        event.remove(
            engine.sync_engine, "before_cursor_execute", count_queries
        )
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())