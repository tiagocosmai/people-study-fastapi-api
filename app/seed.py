from datetime import datetime, timezone

from app.database import get_db
from app.password import hash_password


async def ensure_seed() -> None:
    db = get_db()
    pwd = hash_password("Admin@123")
    now = datetime.now(timezone.utc)
    users = [
        ("admin", "admin@people-api.com", "ADMIN"),
        ("system", "system@people-api.com", "SYSTEM"),
        ("viewer", "viewer@people-api.com", "VIEWER"),
    ]
    for username, email, role in users:
        if await db.users.find_one({"username": username}):
            continue
        await db.users.insert_one(
            {
                "username": username,
                "email": email,
                "password": pwd,
                "role": role,
                "refreshToken": None,
                "createdAt": now,
                "updatedAt": now,
            }
        )
