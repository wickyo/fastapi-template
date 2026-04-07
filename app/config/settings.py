from __future__ import annotations

import os
import tomllib
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from pydantic import BaseModel, Field, computed_field

BASE_DIR = Path(__file__).resolve().parents[2]


def resolve_path(path: str | Path) -> Path:
    candidate = Path(path)
    if candidate.is_absolute():
        return candidate
    return BASE_DIR / candidate


def resolve_profile_file() -> Path:
    explicit = os.getenv("APP_PROFILE_FILE")
    if explicit:
        return resolve_path(explicit)

    app_env = (os.getenv("APP_ENV") or "development").lower()
    environment = "production" if app_env in {"prod", "production"} else "development"
    return BASE_DIR / "profiles" / f"{environment}.toml"


class Settings(BaseModel):
    app_name: str = "FastAPI Enterprise Starter"
    environment_name: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_debug: bool | None = None
    app_reload: bool | None = None
    app_workers: int | None = None
    app_enable_docs: bool | None = None
    cors_allow_origins: list[str] = Field(default_factory=lambda: ["*"])
    app_profile_file: str | None = None
    app_secret_key: str = "change-me"
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"
    log_level: str = "INFO"
    log_dir: str = "logs"
    scheduler_enabled: bool = False
    scheduler_timezone: str = "Asia/Shanghai"
    hot_cache_interval_seconds: int = 300
    hot_cache_ttl_seconds: int = 600
    plc_poll_interval_seconds: int = 10

    mysql_sources: dict[str, dict[str, str | int]] = Field(default_factory=dict)
    redis_key_prefix: str = "starter"
    redis_sources: dict[str, dict[str, str | int]] = Field(default_factory=dict)
    mongo_sources: dict[str, dict[str, str | int]] = Field(default_factory=dict)

    @computed_field
    @property
    def environment(self) -> str:
        value = self.environment_name.lower()
        if value in {"prod", "production"}:
            return "production"
        return "development"

    @computed_field
    @property
    def is_development(self) -> bool:
        return self.environment == "development"

    @computed_field
    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @computed_field
    @property
    def debug(self) -> bool:
        if self.app_debug is not None:
            return self.app_debug
        return self.is_development

    @computed_field
    @property
    def reload(self) -> bool:
        if self.app_reload is not None:
            return self.app_reload
        return self.is_development

    @computed_field
    @property
    def workers(self) -> int:
        if self.app_workers is not None:
            return 1 if self.reload else self.app_workers
        if self.is_development:
            return 1
        cpu_count = os.cpu_count() or 1
        return max(2, cpu_count)

    @computed_field
    @property
    def runtime_workers(self) -> int:
        explicit = os.getenv("UVICORN_WORKERS")
        if explicit and explicit.isdigit():
            return int(explicit)
        return 1 if self.reload else self.workers

    @computed_field
    @property
    def enable_docs(self) -> bool:
        if self.app_enable_docs is not None:
            return self.app_enable_docs
        return self.is_development

    @computed_field
    @property
    def profile_file(self) -> str:
        if self.app_profile_file:
            return self.app_profile_file
        return str(resolve_profile_file())

    def mysql_async_url(self, name: str) -> str:
        source = self.mysql_sources[name]
        user = quote_plus(str(source["user"]))
        password = quote_plus(str(source["password"]))
        return (
            f"mysql+asyncmy://{user}:{password}"
            f"@{source['host']}:{source['port']}/{source['database']}"
        )

    def mysql_sync_url(self, name: str) -> str:
        source = self.mysql_sources[name]
        user = quote_plus(str(source["user"]))
        password = quote_plus(str(source["password"]))
        return (
            f"mysql+pymysql://{user}:{password}"
            f"@{source['host']}:{source['port']}/{source['database']}"
        )

    def redis_url(self, name: str) -> str:
        source = self.redis_sources[name]
        password = source.get("password") or ""
        auth = f":{quote_plus(str(password))}@" if password else ""
        return f"redis://{auth}{source['host']}:{source['port']}/{source['database']}"

    def mongo_uri(self, name: str) -> str:
        source = self.mongo_sources[name]
        user = quote_plus(str(source["user"]))
        password = quote_plus(str(source["password"]))
        auth_db = quote_plus(str(source["auth_db"]))
        return (
            f"mongodb://{user}:{password}"
            f"@{source['host']}:{source['port']}/{auth_db}"
            f"?authSource={auth_db}"
        )

    def mongo_database(self, name: str) -> str:
        return str(self.mongo_sources[name]["database"])


def validate_settings(settings: Settings) -> Settings:
    if settings.environment == "production" and settings.app_secret_key == "change-me":
        raise ValueError("Production environment requires a non-default app_secret_key")
    return settings


@lru_cache
def get_settings() -> Settings:
    profile_path = resolve_profile_file()
    if not profile_path.exists():
        example_path = profile_path.with_suffix(".example.toml")
        raise FileNotFoundError(
            f"Profile file not found: {profile_path}. "
            f"Copy {example_path} to {profile_path} and fill in real values."
        )

    with profile_path.open("rb") as profile_file:
        profile_data = tomllib.load(profile_file)

    settings_data = {
        "app_name": profile_data.get("app_name", "FastAPI Enterprise Starter"),
        "environment_name": profile_path.stem,
        "app_host": profile_data.get("app_host", "0.0.0.0"),
        "app_port": profile_data.get("app_port", 8000),
        "app_debug": profile_data.get("app_debug"),
        "app_reload": profile_data.get("app_reload"),
        "app_workers": profile_data.get("app_workers"),
        "app_enable_docs": profile_data.get("app_enable_docs"),
        "cors_allow_origins": profile_data.get("cors_allow_origins", ["*"]),
        "app_secret_key": profile_data.get("app_secret_key", "change-me"),
        "access_token_expire_minutes": profile_data.get("access_token_expire_minutes", 60),
        "algorithm": profile_data.get("algorithm", "HS256"),
        "log_level": profile_data.get("log_level", "INFO"),
        "log_dir": profile_data.get("log_dir", "logs"),
        "scheduler_enabled": profile_data.get("scheduler_enabled", False),
        "scheduler_timezone": profile_data.get("scheduler_timezone", "Asia/Shanghai"),
        "hot_cache_interval_seconds": profile_data.get("hot_cache_interval_seconds", 300),
        "hot_cache_ttl_seconds": profile_data.get("hot_cache_ttl_seconds", 600),
        "plc_poll_interval_seconds": profile_data.get("plc_poll_interval_seconds", 10),
        "redis_key_prefix": profile_data.get("redis_key_prefix", "starter"),
        "mysql_sources": profile_data.get("mysql", {}),
        "redis_sources": profile_data.get("redis", {}),
        "mongo_sources": profile_data.get("mongo", {}),
        "app_profile_file": str(profile_path),
    }
    return validate_settings(Settings(**settings_data))
