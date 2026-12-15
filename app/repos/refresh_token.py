
from datetime import datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import SessionFactory
from app.models.refresh_token import RefreshToken


class RefreshTokenRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_hash(self, token_hash: str):
        result = await self.session.scalars(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash
            )
        )
        return result.one_or_none()

    async def create(
        self,
        token_hash: str,
        family_id: UUID,
        user_id: int,
        expires_at: datetime,
    ):
        token = RefreshToken(
            token_hash=token_hash,
            family_id=family_id,
            user_id=user_id,
            expires_at=expires_at,
        )
        self.session.add(token)
        await self.session.flush()
        return token

    async def revoke_family(self, family_id: UUID):
        async with SessionFactory() as session:
            async with session.begin():
                await session.execute(
                    update(RefreshToken)
                    .where(RefreshToken.family_id == family_id)
                    .values(revoked=True)
                )
