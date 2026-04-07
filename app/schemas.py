from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class Role(str, Enum):
    ADMIN = "ADMIN"
    SYSTEM = "SYSTEM"
    VIEWER = "VIEWER"


class AuthResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    accessToken: str
    refreshToken: str
    expiresIn: int


class LoginBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str
    password: str


class RefreshBody(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    refreshToken: str


class MessageResponse(BaseModel):
    message: str


class ForgotPasswordBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr


class CreatePersonBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    email: EmailStr
    phone: str | None = None
    document: str | None = None
    birthDate: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    zipCode: str | None = None
    country: str | None = None


class UpdatePersonBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str | None = Field(default=None, min_length=1)
    email: EmailStr | None = None
    phone: str | None = None
    document: str | None = None
    birthDate: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    zipCode: str | None = None
    country: str | None = None


class CreateUserBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=3)
    email: EmailStr
    password: str = Field(min_length=8)
    role: Role


class UpdateUserBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str | None = Field(default=None, min_length=3)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8)
    role: Role | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: str
    username: str
    email: EmailStr
    role: Role
    createdAt: Any
    updatedAt: Any


class PersonResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: str
    name: str
    email: str
    phone: str | None = None
    document: str | None = None
    birthDate: Any | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    zipCode: str | None = None
    country: str | None = None
    createdAt: Any
    updatedAt: Any
