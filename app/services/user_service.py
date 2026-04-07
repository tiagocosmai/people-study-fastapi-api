import re
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from app.database import get_db
from app.errors import ApiError
from app.password import hash_password
from app.schemas import CreateUserBody, Role, UpdateUserBody
from app.serialize import user_doc_to_response


async def create(body: CreateUserBody) -> dict:
    db = get_db()
    if await db.users.find_one({"username": body.username}):
        raise ApiError(409, "Username already exists")
    if await db.users.find_one({"email": body.email}):
        raise ApiError(409, "Email already exists")
    now = datetime.now(timezone.utc)
    doc = {
        "username": body.username,
        "email": body.email,
        "password": hash_password(body.password),
        "role": body.role.value,
        "refreshToken": None,
        "createdAt": now,
        "updatedAt": now,
    }
    res = await db.users.insert_one(doc)
    created = await db.users.find_one({"_id": res.inserted_id})
    return user_doc_to_response(created)


async def find_all(search: str | None) -> list[dict]:
    db = get_db()
    q: dict = {}
    if search and search.strip():
        term = search.strip()
        escaped = re.escape(term)
        ors = [
            {"username": {"$regex": escaped, "$options": "i"}},
            {"email": {"$regex": escaped, "$options": "i"}},
        ]
        up = term.upper()
        for r in Role:
            if r.value == up:
                ors.append({"role": r.value})
                break
        q["$or"] = ors
    cursor = db.users.find(q).sort("createdAt", -1)
    return [user_doc_to_response(d) async for d in cursor]


async def find_one(uid: str) -> dict:
    db = get_db()
    try:
        oid = ObjectId(uid)
    except (InvalidId, TypeError):
        raise ApiError(404, f"User with ID {uid} not found")
    doc = await db.users.find_one({"_id": oid})
    if not doc:
        raise ApiError(404, f"User with ID {uid} not found")
    return user_doc_to_response(doc)


async def update(uid: str, body: UpdateUserBody) -> dict:
    db = get_db()
    try:
        oid = ObjectId(uid)
    except (InvalidId, TypeError):
        raise ApiError(404, f"User with ID {uid} not found")
    user = await db.users.find_one({"_id": oid})
    if not user:
        raise ApiError(404, f"User with ID {uid} not found")
    updates: dict = {}
    if body.username is not None and str(body.username).strip():
        other = await db.users.find_one({"username": body.username})
        if other and str(other["_id"]) != uid:
            raise ApiError(409, "Username already exists")
        updates["username"] = body.username
    if body.email is not None and str(body.email).strip():
        other = await db.users.find_one({"email": str(body.email)})
        if other and str(other["_id"]) != uid:
            raise ApiError(409, "Email already exists")
        updates["email"] = str(body.email)
    if body.password is not None and str(body.password).strip():
        updates["password"] = hash_password(body.password)
    if body.role is not None:
        updates["role"] = body.role.value
    if updates:
        updates["updatedAt"] = datetime.now(timezone.utc)
        await db.users.update_one({"_id": oid}, {"$set": updates})
    doc = await db.users.find_one({"_id": oid})
    return user_doc_to_response(doc)


async def remove(uid: str) -> None:
    db = get_db()
    try:
        oid = ObjectId(uid)
    except (InvalidId, TypeError):
        raise ApiError(404, f"User with ID {uid} not found")
    res = await db.users.delete_one({"_id": oid})
    if res.deleted_count == 0:
        raise ApiError(404, f"User with ID {uid} not found")
