
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import (
    UserRepository,
    RefreshTokenRepository,
    CurrentUser,
)
from app.core.config import settings
from app.core.security import generate_refresh_token, hash_refresh_token
from app.core.tokens import create_access_token
from app.errors import Problem
from app.schemas.auth import (
    UserRegister,
    UserPublic,
    TokenResponse,
    RefreshRequest,
    MessageResponse,
)
from app.services.auth import AuthService


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


def get_auth_service(repo: UserRepository) -> AuthService:
    return AuthService(repo)


@router.post(
    "/register",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description=(
        "Creates a new user account using an email address and password. "
        "The email address is converted to lowercase."
    ),
    responses={
        409: {
            "model": Problem,
            "description": "Email is already registered",
        },
    },
)
async def register(
    data: UserRegister,
    response: Response,
    service: AuthService = Depends(get_auth_service),
):
    user = await service.register(data.email.lower(), data.password)

    if user is None:
        raise HTTPException(409, "Email already registered")

    response.headers["Location"] = f"/api/v1/auth/users/{user.id}"
    return user


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="Log in",
    description=(
        "Authenticates a user with an email address and password. "
        "Returns access and refresh tokens."
    ),
    responses={
        401: {
            "model": Problem,
            "description": "Incorrect email or password",
        },
    },
)
async def login(
    repo: UserRepository,
    refresh_repo: RefreshTokenRepository,
    form: OAuth2PasswordRequestForm = Depends(),
):
    user = await AuthService(repo).authenticate(
        form.username.lower(),
        form.password,
    )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    family_id = uuid4()
    refresh_token = generate_refresh_token()

    await refresh_repo.create(
        token_hash=hash_refresh_token(refresh_token),
        family_id=family_id,
        user_id=user.id,
        expires_at=datetime.now(timezone.utc)
        + timedelta(days=settings.refresh_ttl_days),
    )

    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=refresh_token,
        expires_in=settings.access_ttl_min * 60,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh authentication tokens",
    description=(
        "Exchanges a valid refresh token for a new access token "
        "and a new refresh token. The previous token is invalidated."
    ),
    responses={
        401: {
            "model": Problem,
            "description": (
                "Refresh token is invalid, expired, reused, "
                "revoked, or belongs to an inactive user"
            ),
        },
    },
)
async def refresh_tokens(
    data: RefreshRequest,
    repo: UserRepository,
    refresh_repo: RefreshTokenRepository,
):
    stored = await refresh_repo.get_by_hash(
        hash_refresh_token(data.refresh_token)
    )

    if stored is None:
        raise HTTPException(401, "Invalid refresh token")

    now = datetime.now(timezone.utc)

    if stored.used_at is not None or stored.revoked:
        await refresh_repo.revoke_family(stored.family_id)
        await refresh_repo.session.commit()
        raise HTTPException(401, "Refresh token reuse detected")

    expires_at = stored.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= now:
        raise HTTPException(401, "Refresh token expired")

    user = await repo.get_by_id(stored.user_id)

    if user is None or not user.is_active:
        await refresh_repo.revoke_family(stored.family_id)
        await refresh_repo.session.commit()
        raise HTTPException(401, "User is inactive")

    stored.used_at = now
    new_refresh = generate_refresh_token()

    await refresh_repo.create(
        token_hash=hash_refresh_token(new_refresh),
        family_id=stored.family_id,
        user_id=user.id,
        expires_at=now + timedelta(days=settings.refresh_ttl_days),
    )

    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=new_refresh,
        expires_in=settings.access_ttl_min * 60,
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Log out",
    description=(
        "Revokes the refresh-token family associated with the supplied "
        "refresh token. Returns a confirmation message."
    ),
)
async def logout(
    data: RefreshRequest,
    refresh_repo: RefreshTokenRepository,
):
    stored = await refresh_repo.get_by_hash(
        hash_refresh_token(data.refresh_token)
    )

    if stored is not None:
        await refresh_repo.revoke_family(stored.family_id)

    return MessageResponse(message="Logged out")


@router.get(
    "/me",
    response_model=UserPublic,
    summary="Get current user",
    description=(
        "Returns information about the currently authenticated user. "
        "Requires a valid access token."
    ),
    responses={
        401: {
            "model": Problem,
            "description": "Authentication is required or the token is invalid",
        },
    },
)
async def me(user: CurrentUser):
    return user
