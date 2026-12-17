import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings


async def main():
    engine = create_async_engine(settings.database_url)

    try:
        async with engine.connect() as connection:
            print("1. Проверка индекса:")

            result = await connection.execute(text("""
                SELECT indexname
                FROM pg_indexes
                WHERE tablename = 'bicycles'
                  AND indexname = 'ix_bicycles_brand_model'
            """))

            indexes = result.fetchall()

            if indexes:
                print("Индекс ix_bicycles_brand_model существует.")
            else:
                print("Индекс не найден!")

            print("\n2. EXPLAIN ANALYZE:")

            plan = await connection.execute(text("""
                EXPLAIN ANALYZE
                SELECT *
                FROM bicycles
                WHERE brand = 'Trek'
                  AND model = 'Test Bike'
            """))

            for row in plan.fetchall():
                print(row[0])

    except Exception as error:
        print("Ошибка:", error)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())