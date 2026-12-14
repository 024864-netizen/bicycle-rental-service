
from app.repos.customer import CustomerRepo


class CustomerService:
    def __init__(self, repo: CustomerRepo):
        self.repo = repo

    async def list_customers(self, limit: int, offset: int):
        return await self.repo.list(limit, offset)

    async def get_customer(self, customer_id: int):
        return await self.repo.get(customer_id)

    async def create_customer(self, data: dict):
        return await self.repo.create(data)

    async def update_customer(self, customer_id: int, data: dict):
        return await self.repo.update(customer_id, data)

    async def delete_customer(self, customer_id: int) -> bool:
        return await self.repo.delete(customer_id)
