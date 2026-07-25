import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from .config import Settings
from .report_service import DailyReportService

LOGGER = logging.getLogger(__name__)


def build_scheduler(settings: Settings) -> AsyncIOScheduler:
    hour, minute = settings.report_hour_minute
    scheduler = AsyncIOScheduler(timezone=settings.timezone)
    service = DailyReportService(settings)
    scheduler.add_job(
        service.run,
        CronTrigger(hour=hour, minute=minute, timezone=settings.timezone),
        id="daily_report", replace_existing=True, coalesce=True,
        misfire_grace_time=3600, max_instances=1,
    )
    LOGGER.info("Reporte programado todos los días a las %s (%s)", settings.report_time, settings.timezone_name)
    return scheduler
