from __future__ import annotations

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config.settings import get_settings

mongo_clients: dict[str, AsyncIOMotorClient] = {}


async def connect_mongo() -> None:
    global mongo_clients
    settings = get_settings()
    mongo_clients = {
        name: AsyncIOMotorClient(settings.mongo_uri(name))
        for name in settings.mongo_sources
    }
    for client in mongo_clients.values():
        await client.admin.command("ping")


async def close_mongo() -> None:
    global mongo_clients
    for client in mongo_clients.values():
        client.close()
    mongo_clients = {}


def get_mongo_database(name: str) -> AsyncIOMotorDatabase:
    client = mongo_clients.get(name)
    if client is None:
        raise RuntimeError(f"Mongo client '{name}' is not initialized")
    settings = get_settings()
    return client[settings.mongo_database(name)]
