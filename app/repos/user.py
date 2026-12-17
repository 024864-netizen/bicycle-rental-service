
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.scalars(
            select(User).where(User.email == email)
        )
        return result.one_or_none()

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)

    async def create(
        self,
        email: str,
        password_hash: str,
    ) -> User:
        user = User(
            email=email,
            pw_hash=password_hash,
            role="user",
            is_active=True,
        )
        self.session.add(user)
        await self.session.flush()
        return user
