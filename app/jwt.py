import hashlib
from datetime import datetime, timedelta, timezone

import jwt

from app.config import settings


def _key_from_secret(secret: str) -> bytes:
    return hashlib.sha256(secret.encode("utf-8")).digest()


def create_access_token(sub: str, username: str, role: str) -> str:
    exp = settings.jwt_expiration_seconds
    now = datetime.now(timezone.utc)
    payload = {
        "sub": sub,
        "username": username,
        "role": role,
        "type": "access",
        "exp": now + timedelta(seconds=exp),
        "iat": now,
    }
    return jwt.encode(payload, _key_from_secret(settings.jwt_secret), algorithm="HS256")


def create_refresh_token(sub: str, username: str, role: str) -> str:
    exp = settings.jwt_expiration_seconds
    now = datetime.now(timezone.utc)
    payload = {
        "sub": sub,
        "username": username,
        "role": role,
        "type": "refresh",
        "exp": now + timedelta(seconds=exp),
        "iat": now,
    }
    return jwt.encode(
        payload, _key_from_secret(settings.jwt_refresh_secret), algorithm="HS256"
    )


def parse_access_token(token: str) -> dict:
    return jwt.decode(
        token,
        _key_from_secret(settings.jwt_secret),
        algorithms=["HS256"],
    )


def parse_refresh_token(token: str) -> dict:
    return jwt.decode(
        token,
        _key_from_secret(settings.jwt_refresh_secret),
        algorithms=["HS256"],
    )
