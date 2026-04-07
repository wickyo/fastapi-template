from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.common.logging import get_logger
from app.config.settings import get_settings

logger = get_logger("app.scheduler")
_scheduler: AsyncIOScheduler | None = None


def task_scheduler() -> AsyncIOScheduler:
    settings = get_settings()
    scheduler = AsyncIOScheduler(timezone=settings.scheduler_timezone)

    # 模板默认不注册任何业务 job。
    # 具体项目落地时，在这里按需添加 scheduler.add_job(...)。

    scheduler.start()
    logger.info("scheduler_started: jobs=%s", [job.id for job in scheduler.get_jobs()])
    return scheduler


def start_scheduler() -> None:
    global _scheduler
    settings = get_settings()
    if not settings.scheduler_enabled:
        logger.info("scheduler_disabled")
        return

    if _scheduler is not None and _scheduler.running:
        return

    _scheduler = task_scheduler()


async def shutdown_scheduler() -> None:
    global _scheduler
    if _scheduler is None:
        return
    _scheduler.shutdown(wait=False)
    logger.info("scheduler_stopped")
    _scheduler = None
