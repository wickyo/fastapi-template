from __future__ import annotations

import argparse
import asyncio

from app.common.logging import configure_logging, get_logger
from app.tasks.scheduler import shutdown_scheduler, start_scheduler

configure_logging()
logger = get_logger("app.task_runner")


async def run_scheduler() -> None:
    start_scheduler()
    logger.info("task_runner_started: runner=scheduler")

    try:
        await asyncio.Event().wait()
    finally:
        await shutdown_scheduler()
        logger.info("task_runner_stopped: runner=scheduler")


RUNNERS = {
    "scheduler": run_scheduler,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Task runner entrypoint")
    parser.add_argument(
        "runner",
        choices=sorted(RUNNERS.keys()),
        nargs="?",
        default="scheduler",
        help="Runner name",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    asyncio.run(RUNNERS[args.runner]())


if __name__ == "__main__":
    main()
