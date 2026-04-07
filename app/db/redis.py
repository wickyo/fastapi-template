from __future__ import annotations

import redis.asyncio as redis

from app.config.settings import get_settings

redis_clients: dict[str, redis.Redis] = {}


async def connect_redis() -> None:
    global redis_clients
    settings = get_settings()
    redis_clients = {
        name: redis.from_url(settings.redis_url(name), decode_responses=True)
        for name in settings.redis_sources
    }
    for client in redis_clients.values():
        await client.ping()


async def close_redis() -> None:
    global redis_clients
    for client in redis_clients.values():
        await client.aclose()
    redis_clients = {}


def get_redis_client(name: str) -> redis.Redis:
    client = redis_clients.get(name)
    if client is None:
        raise RuntimeError(f"Redis client '{name}' is not initialized")
    return client
