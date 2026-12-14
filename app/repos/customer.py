
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.models.rental import Rental


class CustomerRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Customer]:
        query = (
            select(Customer)
            .order_by(Customer.id)
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.scalars(query)
        return list(result.all())

    async def get(self, customer_id: int) -> Customer | None:
        return await self.session.get(Customer, customer_id)

    async def create(self, data: dict) -> Customer:
        customer = Customer(**data)
        self.session.add(customer)
        await self.session.flush()
        return customer

    async def update(
        self,
        customer_id: int,
        data: dict,
    ) -> Customer | None:
        customer = await self.get(customer_id)
        if customer is None:
            return None

        for key, value in data.items():
            setattr(customer, key, value)

        await self.session.flush()
        return customer

    async def delete(self, customer_id: int) -> bool:
        customer = await self.get(customer_id)
        if customer is None:
            return False

        rental_query = select(Rental.id).where(
            Rental.customer_id == customer_id
        ).limit(1)

        has_rentals = await self.session.scalar(rental_query)

        if has_rentals is not None:
            raise ValueError(
                "Неможливо видалити клієнта, який має оренди"
            )

        await self.session.delete(customer)
        await self.session.flush()
        return True
