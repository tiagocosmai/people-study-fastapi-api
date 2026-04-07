from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.deps import require_roles
from app.schemas import CreateUserBody, MessageResponse, UpdateUserBody
from app.services import user_service

router = APIRouter(prefix="/api/user", tags=["Users"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create(
    body: CreateUserBody,
    _p: Annotated[dict, Depends(require_roles("ADMIN"))],
):
    return await user_service.create(body)


@router.get("")
async def find_all(
    _p: Annotated[dict, Depends(require_roles("ADMIN", "SYSTEM"))],
    search: str | None = Query(None),
):
    return await user_service.find_all(search)


@router.get("/{uid}")
async def find_one(
    uid: str,
    _p: Annotated[dict, Depends(require_roles("ADMIN", "SYSTEM"))],
):
    return await user_service.find_one(uid)


@router.put("/{uid}")
async def update(
    uid: str,
    body: UpdateUserBody,
    _p: Annotated[dict, Depends(require_roles("ADMIN"))],
):
    return await user_service.update(uid, body)


@router.delete("/{uid}")
async def remove(
    uid: str,
    _p: Annotated[dict, Depends(require_roles("ADMIN"))],
):
    await user_service.remove(uid)
    return MessageResponse(message="User deleted successfully")
