from __future__ import annotations

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.security import decode_token
from app.db.mysql import get_db
from app.models.user import User
from app.repositories.user import UserRepository


def get_bearer_token(request: Request) -> str:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    authorization = request.headers.get("Authorization")
    if not authorization or not authorization.startswith("Bearer "):
        raise unauthorized

    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise unauthorized
    return token


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db("identity")),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token = get_bearer_token(request)

    try:
        payload = decode_token(token)
    except ValueError as exc:
        raise unauthorized from exc

    subject = payload.get("sub")
    if subject is None:
        raise unauthorized

    try:
        user_id = int(subject)
    except (TypeError, ValueError) as exc:
        raise unauthorized from exc

    user = await UserRepository(db).get_by_id(user_id=user_id)
    if user is None or not user.is_active:
        raise unauthorized

    return user
