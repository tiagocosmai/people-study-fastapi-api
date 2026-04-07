from typing import Annotated

from fastapi import Depends, Request

from app.errors import ApiError
from app.jwt import parse_access_token


async def get_current_principal(request: Request) -> dict:
    auth = request.headers.get("Authorization")
    if not auth or not auth.startswith("Bearer "):
        raise ApiError(401, "Invalid or expired token")
    token = auth[7:].strip()
    try:
        claims = parse_access_token(token)
        if claims.get("type") != "access":
            raise ApiError(401, "Invalid or expired token")
        return {
            "sub": claims["sub"],
            "username": claims["username"],
            "role": claims["role"],
        }
    except ApiError:
        raise
    except Exception:
        raise ApiError(401, "Invalid or expired token")


def require_roles(*roles: str):
    async def dep(principal: dict = Depends(get_current_principal)) -> dict:
        if principal["role"] not in roles:
            raise ApiError(403, "Insufficient permissions")
        return principal

    return dep
