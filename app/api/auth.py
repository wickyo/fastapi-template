from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.response import success_response
from app.db.mysql import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse
from app.schemas.common import ApiResponse
from app.schemas.user import UserCreate, UserRead
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=ApiResponse[UserRead], status_code=status.HTTP_201_CREATED)
async def register_user(
    payload: UserCreate,
    db: AsyncSession = Depends(get_db("identity")),
) -> ApiResponse[UserRead]:
    user = await AuthService(db=db).register(payload=payload)
    return success_response(UserRead.model_validate(user), msg="注册成功")


@router.post("/login", response_model=ApiResponse[LoginResponse])
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db("identity")),
) -> ApiResponse[LoginResponse]:
    result = await AuthService(db=db).login(
        email=payload.email,
        password=payload.password,
    )
    return success_response(result, msg="登录成功")


@router.get("/me", response_model=ApiResponse[UserRead])
async def get_profile(current_user: User = Depends(get_current_user)) -> ApiResponse[UserRead]:
    return success_response(UserRead.model_validate(current_user), msg="获取成功")
