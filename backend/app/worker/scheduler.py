"""Background worker: periodically checks all active tracked items.

Run with:  python -m app.worker.scheduler
"""

import logging
from datetime import datetime, timezone

from apscheduler.schedulers.blocking import BlockingScheduler

from app.core.container import build_price_check_service
from app.core.config import get_settings
from app.core.database import session_scope
from app.core.logging import setup_logging

log = logging.getLogger("worker")


def run_price_checks() -> None:
    settings = get_settings()
    with session_scope() as db:
        count = build_price_check_service(db, settings).check_all_active()
    log.info("Checked %d tracked items", count)


def main() -> None:
    setup_logging()
    settings = get_settings()
    scheduler = BlockingScheduler(timezone="UTC")
    scheduler.add_job(
        run_price_checks,
        "interval",
        minutes=settings.check_interval_minutes,
        next_run_time=datetime.now(timezone.utc),  # run once on startup
        max_instances=1,
        coalesce=True,
    )
    log.info("Worker started; checking every %d min", settings.check_interval_minutes)
    scheduler.start()


if __name__ == "__main__":
    main()
