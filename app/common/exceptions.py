from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.common import codes
from app.common.logging import get_logger, request_id_context

logger = get_logger("app.exceptions")


def error_response(
    *,
    code: int,
    message: str,
    request_id: str,
    details: Any = None,
    status_code: int,
) -> JSONResponse:
    payload = {
        "code": code,
        "msg": message,
        "data": details,
        "request_id": None if request_id == "-" else request_id,
    }
    return JSONResponse(status_code=status_code, content=payload)


def map_error_code(status_code: int) -> int:
    mapping = {
        status.HTTP_400_BAD_REQUEST: codes.BAD_REQUEST,
        status.HTTP_401_UNAUTHORIZED: codes.UNAUTHORIZED,
        status.HTTP_403_FORBIDDEN: codes.FORBIDDEN,
        status.HTTP_404_NOT_FOUND: codes.NOT_FOUND,
        status.HTTP_422_UNPROCESSABLE_ENTITY: codes.VALIDATION_ERROR,
        status.HTTP_500_INTERNAL_SERVER_ERROR: codes.INTERNAL_SERVER_ERROR,
    }
    return mapping.get(status_code, status_code * 100)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def handle_http_exception(_: Request, exc: HTTPException) -> JSONResponse:
        request_id = request_id_context.get()
        level = logger.warning if exc.status_code < 500 else logger.error
        level("HTTPException status=%s detail=%s", exc.status_code, exc.detail)
        return error_response(
            code=map_error_code(exc.status_code),
            message=str(exc.detail),
            request_id=request_id,
            status_code=exc.status_code,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_exception(_: Request, exc: RequestValidationError) -> JSONResponse:
        request_id = request_id_context.get()
        logger.warning("Validation failed: %s", exc.errors())
        return error_response(
            code=map_error_code(status.HTTP_422_UNPROCESSABLE_ENTITY),
            message="请求参数校验失败",
            request_id=request_id,
            details=exc.errors(),
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(_: Request, exc: Exception) -> JSONResponse:
        request_id = request_id_context.get()
        logger.exception("%s failed: exception_type=%s", "unhandled_exception", exc.__class__.__name__)
        return error_response(
            code=map_error_code(status.HTTP_500_INTERNAL_SERVER_ERROR),
            message="服务器内部错误",
            request_id=request_id,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
