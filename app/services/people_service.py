import re
from datetime import date, datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from app.database import get_db
from app.errors import ApiError
from app.schemas import CreatePersonBody, UpdatePersonBody
from app.serialize import person_doc_to_response


def _parse_birth_date(s: str | None) -> datetime | None:
    if s is None or not str(s).strip():
        return None
    s = str(s).strip()
    if "T" in s:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    d = date.fromisoformat(s)
    return datetime(d.year, d.month, d.day, tzinfo=timezone.utc)


async def create(body: CreatePersonBody) -> dict:
    db = get_db()
    now = datetime.now(timezone.utc)
    doc = {
        "name": body.name,
        "email": body.email,
        "phone": body.phone,
        "document": body.document,
        "birthDate": _parse_birth_date(body.birthDate),
        "address": body.address,
        "city": body.city,
        "state": body.state,
        "zipCode": body.zipCode,
        "country": body.country,
        "createdAt": now,
        "updatedAt": now,
    }
    res = await db.people.insert_one(doc)
    created = await db.people.find_one({"_id": res.inserted_id})
    return person_doc_to_response(created)


async def find_all(search: str | None) -> list[dict]:
    db = get_db()
    q: dict = {}
    if search and search.strip():
        term = search.strip()
        escaped = re.escape(term)
        ors = [
            {f: {"$regex": escaped, "$options": "i"}}
            for f in (
                "name",
                "email",
                "phone",
                "document",
                "address",
                "city",
                "state",
                "zipCode",
                "country",
            )
        ]
        q["$or"] = ors
    cursor = db.people.find(q).sort("createdAt", -1)
    return [person_doc_to_response(d) async for d in cursor]


async def find_one(pid: str) -> dict:
    db = get_db()
    try:
        oid = ObjectId(pid)
    except (InvalidId, TypeError):
        raise ApiError(404, f"Person with ID {pid} not found")
    doc = await db.people.find_one({"_id": oid})
    if not doc:
        raise ApiError(404, f"Person with ID {pid} not found")
    return person_doc_to_response(doc)


async def update(pid: str, body: UpdatePersonBody) -> dict:
    db = get_db()
    try:
        oid = ObjectId(pid)
    except (InvalidId, TypeError):
        raise ApiError(404, f"Person with ID {pid} not found")
    existing = await db.people.find_one({"_id": oid})
    if not existing:
        raise ApiError(404, f"Person with ID {pid} not found")
    updates: dict = {}
    if body.name is not None and str(body.name).strip():
        updates["name"] = body.name
    if body.email is not None and str(body.email).strip():
        updates["email"] = str(body.email)
    if body.phone is not None:
        updates["phone"] = body.phone
    if body.document is not None:
        updates["document"] = body.document
    if body.birthDate is not None:
        updates["birthDate"] = _parse_birth_date(body.birthDate)
    if body.address is not None:
        updates["address"] = body.address
    if body.city is not None:
        updates["city"] = body.city
    if body.state is not None:
        updates["state"] = body.state
    if body.zipCode is not None:
        updates["zipCode"] = body.zipCode
    if body.country is not None:
        updates["country"] = body.country
    if updates:
        updates["updatedAt"] = datetime.now(timezone.utc)
        await db.people.update_one({"_id": oid}, {"$set": updates})
    doc = await db.people.find_one({"_id": oid})
    return person_doc_to_response(doc)


async def remove(pid: str) -> None:
    db = get_db()
    try:
        oid = ObjectId(pid)
    except (InvalidId, TypeError):
        raise ApiError(404, f"Person with ID {pid} not found")
    res = await db.people.delete_one({"_id": oid})
    if res.deleted_count == 0:
        raise ApiError(404, f"Person with ID {pid} not found")
