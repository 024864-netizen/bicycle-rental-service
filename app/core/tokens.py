
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt

from app.core.config import settings


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "exp": now + timedelta(minutes=settings.access_ttl_min),
        "typ": "access",
    }

    return jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=settings.jwt_alg,
    )


def create_refresh_token_payload(user_id: int, family_id=None):
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "exp": now + timedelta(days=settings.refresh_ttl_days),
        "typ": "refresh",
        "jti": str(uuid4()),
    }

    if family_id is not None:
        payload["family"] = str(family_id)

    return payload


def decode_token(token: str) -> dict:
    return jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.jwt_alg],
        options={"require": ["sub", "exp", "typ"]},
    )
