from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.database import get_db

router = APIRouter(tags=["Health"])


@router.get("/health")
@router.get("/health-check")
async def health():
    try:
        db = get_db()
        await db.users.count_documents({})
        db_status = {"status": "up"}
        body = {
            "status": "ok",
            "info": {"database": db_status},
            "error": {},
            "details": {"database": db_status},
        }
        return JSONResponse(content=body)
    except Exception:
        return JSONResponse(status_code=503, content={})
