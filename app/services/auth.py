from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.logging import get_logger
from app.common.security import create_access_token, hash_password, verify_password
from app.repositories.user import UserRepository
from app.schemas.auth import LoginResponse
from app.schemas.user import UserCreate

logger = get_logger("app.auth")


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repository = UserRepository(db)

    async def register(self, *, payload: UserCreate):
        if await self.user_repository.get_by_email(payload.email):
            logger.warning("Register rejected for existing email: %s", payload.email)
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

        try:
            user = await self.user_repository.create(
                email=payload.email,
                full_name=payload.full_name,
                hashed_password=hash_password(payload.password),
            )
            await self.db.commit()
            await self.db.refresh(user)
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists") from exc
        except Exception:
            await self.db.rollback()
            raise

        logger.info("User registered: %s", payload.email)
        return user

    async def login(self, *, email: str, password: str) -> LoginResponse:
        user = await self.user_repository.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            logger.warning("Login rejected for email: %s", email)
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

        token = create_access_token(user.id)
        logger.info("User logged in: %s", email)
        return LoginResponse(access_token=token)
