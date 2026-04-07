from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.deps import require_roles
from app.schemas import CreatePersonBody, MessageResponse, UpdatePersonBody
from app.services import people_service

router = APIRouter(prefix="/api/people", tags=["People"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create(
    body: CreatePersonBody,
    _p: Annotated[dict, Depends(require_roles("ADMIN", "SYSTEM"))],
):
    return await people_service.create(body)


@router.get("")
async def find_all(
    _p: Annotated[dict, Depends(require_roles("ADMIN", "SYSTEM", "VIEWER"))],
    search: str | None = Query(None),
):
    return await people_service.find_all(search)


@router.get("/{pid}")
async def find_one(
    pid: str,
    _p: Annotated[dict, Depends(require_roles("ADMIN", "SYSTEM", "VIEWER"))],
):
    return await people_service.find_one(pid)


@router.put("/{pid}")
async def update(
    pid: str,
    body: UpdatePersonBody,
    _p: Annotated[dict, Depends(require_roles("ADMIN", "SYSTEM"))],
):
    return await people_service.update(pid, body)


@router.delete("/{pid}")
async def remove(
    pid: str,
    _p: Annotated[dict, Depends(require_roles("ADMIN", "SYSTEM"))],
):
    await people_service.remove(pid)
    return MessageResponse(message="Person deleted successfully")
