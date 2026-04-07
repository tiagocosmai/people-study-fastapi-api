from datetime import datetime
from typing import Any


def _iso(dt: Any) -> Any:
    if dt is None:
        return None
    if isinstance(dt, datetime):
        return dt.isoformat().replace("+00:00", "Z")
    return dt


def person_doc_to_response(doc: dict) -> dict:
    d = {k: v for k, v in doc.items() if k != "_id"}
    d["id"] = str(doc["_id"])
    d["birthDate"] = _iso(d.get("birthDate"))
    d["createdAt"] = _iso(d.get("createdAt"))
    d["updatedAt"] = _iso(d.get("updatedAt"))
    return d


def user_doc_to_response(doc: dict) -> dict:
    d = {k: v for k, v in doc.items() if k not in ("_id", "password", "refreshToken")}
    d["id"] = str(doc["_id"])
    d["createdAt"] = _iso(d.get("createdAt"))
    d["updatedAt"] = _iso(d.get("updatedAt"))
    return d
