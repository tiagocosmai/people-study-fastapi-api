from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from app.database import get_db
from app.errors import ApiError
from app.jwt import create_access_token, create_refresh_token, parse_refresh_token
from app.password import verify_password
from app.schemas import AuthResponse, LoginBody, MessageResponse, RefreshBody


async def login(body: LoginBody) -> AuthResponse:
    db = get_db()
    user = await db.users.find_one({"username": body.username})
    if not user or not verify_password(body.password, user["password"]):
        raise ApiError(401, "Invalid credentials")
    return await _issue_tokens(user)


async def refresh(body: RefreshBody) -> AuthResponse:
    if not body.refreshToken or not str(body.refreshToken).strip():
        raise ApiError(400, "Refresh token is required")
    db = get_db()
    try:
        claims = parse_refresh_token(body.refreshToken)
    except Exception:
        raise ApiError(401, "Invalid or expired refresh token")
    if claims.get("type") != "refresh":
        raise ApiError(401, "Invalid token type")
    sub = claims.get("sub")
    try:
        oid = ObjectId(sub)
    except (InvalidId, TypeError):
        raise ApiError(401, "Invalid refresh token")
    user = await db.users.find_one({"_id": oid})
    if not user or user.get("refreshToken") != body.refreshToken:
        raise ApiError(401, "Invalid refresh token")
    return await _issue_tokens(user)


async def _issue_tokens(user: dict) -> AuthResponse:
    db = get_db()
    uid = str(user["_id"])
    access = create_access_token(uid, user["username"], user["role"])
    refresh = create_refresh_token(uid, user["username"], user["role"])
    now = datetime.now(timezone.utc)
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"refreshToken": refresh, "updatedAt": now}},
    )
    return AuthResponse(accessToken=access, refreshToken=refresh, expiresIn=3600)


async def forgot_password(_email: str) -> MessageResponse:
    return MessageResponse(
        message="If the email exists, a password reset link will be sent. Check your inbox."
    )
