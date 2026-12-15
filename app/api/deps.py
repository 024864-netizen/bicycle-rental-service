
from typing import Annotated

from fastapi import Depends, HTTPException, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.tokens import decode_token
from app.models.user import User
from app.repos.user import UserRepo
from app.repos.refresh_token import RefreshTokenRepo
from app.repos.bicycle import BicycleRepo
from app.repos.customer import CustomerRepo
from app.repos.rental import RentalRepo


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/token"
)


def get_bicycle_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> BicycleRepo:
    return BicycleRepo(session)


def get_customer_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CustomerRepo:
    return CustomerRepo(session)


def get_rental_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> RentalRepo:
    return RentalRepo(session)


def get_user_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRepo:
    return UserRepo(session)


def get_refresh_token_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> RefreshTokenRepo:
    return RefreshTokenRepo(session)


UserRepository = Annotated[UserRepo, Depends(get_user_repo)]
RefreshTokenRepository = Annotated[
    RefreshTokenRepo,
    Depends(get_refresh_token_repo),
]


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    repo: UserRepository,
) -> User:
    try:
        payload = decode_token(token)

        if payload.get("typ") != "access":
            raise ValueError("Wrong token type")

        user_id = int(payload["sub"])

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await repo.get_by_id(user_id)

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Inactive or unknown user",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*allowed_roles: str):
    async def role_checker(user: CurrentUser) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions",
            )
        return user

    return role_checker


def pagination(
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0, le=2147483647)] = 0,
) -> dict[str, int]:
    return {"limit": limit, "offset": offset}


BicycleRepository = Annotated[BicycleRepo, Depends(get_bicycle_repo)]
CustomerRepository = Annotated[CustomerRepo, Depends(get_customer_repo)]
RentalRepository = Annotated[RentalRepo, Depends(get_rental_repo)]
Pagination = Annotated[dict[str, int], Depends(pagination)]
