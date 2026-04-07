from __future__ import annotations

import os
from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.common.exceptions import register_exception_handlers
from app.common.logging import configure_logging, get_logger, request_id_context
from app.config.settings import get_settings
from app.db.mongo import close_mongo
from app.db.mysql import close_mysql
from app.db.redis import close_redis

configure_logging()
logger = get_logger("app")


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    logger.info(
        "应用启动完成\n环境: %s\n配置: %s\n监听: %s:%s\n文档: %s\n工作进程: %s (pid=%s)\n调度器: %s\nMySQL 数据源: %s\nRedis 数据源: %s\nMongo 数据源: %s",
        settings.environment,
        settings.profile_file,
        settings.app_host,
        settings.app_port,
        settings.enable_docs,
        settings.runtime_workers,
        os.getpid(),
        "独立 worker 进程",
        sorted(settings.mysql_sources.keys()),
        sorted(settings.redis_sources.keys()),
        sorted(settings.mongo_sources.keys()),
    )
    yield
    await close_redis()
    await close_mongo()
    await close_mysql()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        docs_url="/docs" if settings.enable_docs else None,
        redoc_url="/redoc" if settings.enable_docs else None,
        openapi_url="/openapi.json" if settings.enable_docs else None,
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid4()))
        token = request_id_context.set(request_id)
        started_at = perf_counter()
        try:
            response = await call_next(request)
            duration_ms = (perf_counter() - started_at) * 1000
        except Exception:
            duration_ms = (perf_counter() - started_at) * 1000
            logger.exception(
                "%s failed: method=%s path=%s status=500 duration_ms=%.2f",
                "request_handling",
                request.method,
                request.url.path,
                duration_ms,
            )
            request_id_context.reset(token)
            raise

        response.headers["X-Request-ID"] = request_id
        logger.info("%s %s -> %s %.2fms", request.method, request.url.path, response.status_code, duration_ms)
        request_id_context.reset(token)
        return response

    app.include_router(api_router)
    return app


app = create_app()
