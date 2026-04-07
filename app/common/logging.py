from __future__ import annotations

import logging
import sys
from contextvars import ContextVar
from logging.config import dictConfig
from pathlib import Path

from app.config.settings import get_settings

request_id_context: ContextVar[str] = ContextVar("request_id", default="-")
_configured = False


class RequestIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        request_id = request_id_context.get()
        record.request_id = request_id
        record.request_tag = "" if request_id == "-" else f" [request_id={request_id}]"
        return True


class MaxLevelFilter(logging.Filter):
    def __init__(self, level: int):
        super().__init__()
        self.level = level

    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno <= self.level


def configure_logging() -> None:
    global _configured
    if _configured:
        return

    settings = get_settings()
    log_dir = Path(settings.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "filters": {
                "request_id": {"()": "app.common.logging.RequestIdFilter"},
                "max_info": {"()": "app.common.logging.MaxLevelFilter", "level": logging.INFO},
            },
            "formatters": {
                "standard": {
                    "format": "%(asctime)s %(levelname)s [%(name)s]%(request_tag)s %(message)s",
                }
            },
            "handlers": {
                "console_stdout": {
                    "class": "logging.StreamHandler",
                    "level": settings.log_level,
                    "formatter": "standard",
                    "filters": ["request_id", "max_info"],
                    "stream": sys.stdout,
                },
                "console_stderr": {
                    "class": "logging.StreamHandler",
                    "level": "WARNING",
                    "formatter": "standard",
                    "filters": ["request_id"],
                    "stream": sys.stderr,
                },
                "app_file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "level": settings.log_level,
                    "formatter": "standard",
                    "filters": ["request_id"],
                    "filename": str(log_dir / "app.log"),
                    "maxBytes": 10485760,
                    "backupCount": 10,
                    "encoding": "utf-8",
                },
                "error_file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "level": "ERROR",
                    "formatter": "standard",
                    "filters": ["request_id"],
                    "filename": str(log_dir / "error.log"),
                    "maxBytes": 10485760,
                    "backupCount": 10,
                    "encoding": "utf-8",
                },
            },
            "root": {
                "level": settings.log_level,
                "handlers": ["console_stdout", "console_stderr", "app_file", "error_file"],
            },
        }
    )
    _configured = True


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
