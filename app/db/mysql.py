from __future__ import annotations

from collections.abc import AsyncGenerator, Callable

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import get_settings

mysql_engines: dict[str, AsyncEngine] = {}
mysql_session_factories: dict[str, async_sessionmaker[AsyncSession]] = {}


def initialize_mysql() -> None:
    if mysql_engines:
        return

    settings = get_settings()
    for name in settings.mysql_sources:
        engine = create_async_engine(settings.mysql_async_url(name), pool_pre_ping=True)
        mysql_engines[name] = engine
        mysql_session_factories[name] = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)


def build_session_dependency(
    session_factory: async_sessionmaker[AsyncSession],
) -> Callable[[], AsyncGenerator[AsyncSession, None]]:
    async def get_session() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            yield session

    return get_session


def get_db(name: str) -> Callable[[], AsyncGenerator[AsyncSession, None]]:
    settings = get_settings()
    if name not in settings.mysql_sources:
        raise KeyError(f"Unknown MySQL database dependency: {name}")

    async def dependency() -> AsyncGenerator[AsyncSession, None]:
        initialize_mysql()
        async with mysql_session_factories[name]() as session:
            yield session

    return dependency


def get_session_factory(name: str) -> async_sessionmaker[AsyncSession]:
    settings = get_settings()
    if name not in settings.mysql_sources:
        raise KeyError(f"Unknown MySQL session factory: {name}")
    initialize_mysql()
    return mysql_session_factories[name]


async def connect_mysql() -> None:
    initialize_mysql()
    for engine in mysql_engines.values():
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))


async def close_mysql() -> None:
    for engine in mysql_engines.values():
        await engine.dispose()
    mysql_engines.clear()
    mysql_session_factories.clear()
