from fastapi import APIRouter

from app.schemas import ForgotPasswordBody, LoginBody, MessageResponse, RefreshBody
from app.services import auth_service

router = APIRouter(prefix="/api/user", tags=["Authentication"])


@router.post("/login")
async def login(body: LoginBody):
    return await auth_service.login(body)


@router.post("/refresh")
async def refresh(body: RefreshBody):
    return await auth_service.refresh(body)


@router.post("/forgot-password")
async def forgot_password(body: ForgotPasswordBody):
    return await auth_service.forgot_password(body.email)
