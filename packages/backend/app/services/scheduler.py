import logging
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.db.database import async_session_factory
from app.services.graph_sync import sync_all_tenants

logger = logging.getLogger("nexo.scheduler")

scheduler = AsyncIOScheduler()


async def _run_graph_sync() -> None:
    """Scheduled job: sync all tenants with Entra ID."""
    logger.info("Scheduled Graph Sync starting...")
    async with async_session_factory() as db:
        try:
            stats = await sync_all_tenants(db)
            await db.commit()
            logger.info("Scheduled Graph Sync completed: %s", stats)
        except Exception:
            await db.rollback()
            logger.exception("Scheduled Graph Sync failed")


async def _check_token_expiry() -> None:
    """Scheduled job: check for expiring OAuth tokens and notify admins."""
    logger.info("Checking token expiry...")
    # In production: query tenants, check token validity, send email notifications
    # for tokens expiring within 7 days or 1 day


def start_scheduler() -> None:
    """Start the APScheduler with all recurring jobs."""
    scheduler.add_job(
        _run_graph_sync,
        trigger=IntervalTrigger(minutes=20),
        id="graph_sync",
        name="Entra ID Graph Sync (all tenants)",
        replace_existing=True,
    )

    scheduler.add_job(
        _check_token_expiry,
        trigger=IntervalTrigger(hours=24),
        id="token_expiry_check",
        name="OAuth Token Expiry Check",
        replace_existing=True,
    )

    scheduler.start()
    logger.info("Scheduler started with %d jobs", len(scheduler.get_jobs()))


def stop_scheduler() -> None:
    """Gracefully stop the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")
