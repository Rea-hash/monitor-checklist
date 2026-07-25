from __future__ import annotations

import logging
from datetime import date, datetime
from .agencies import load_agencies
from .compliance import build_compliance_report
from .config import Settings
from .database import Database
from .pdf_generator import generate_pdf
from .telegram_client import TelegramClient

LOGGER = logging.getLogger(__name__)


class DailyReportService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.db = Database(settings.database_path)
        self.telegram = TelegramClient(settings.telegram_bot_token, settings.telegram_chat_id)

    def run(self, report_date: date | None = None, send: bool = True):
        now = datetime.now(self.settings.timezone)
        report_date = report_date or now.date()
        agencies = load_agencies(self.settings.agencies_file)
        submissions = self.db.get_submissions(report_date)
        report = build_compliance_report(agencies, submissions, report_date, now)
        pdf = generate_pdf(report, self.settings.reports_dir, self.settings.pdf_title)
        try:
            message_id = self.telegram.send_daily_report(report, pdf) if send else None
            self.db.save_report(report, str(pdf), "sent" if send else "generated", message_id)
        except Exception as exc:
            self.db.save_report(report, str(pdf), "error", error_message=str(exc))
            LOGGER.exception("Error enviando el reporte diario")
            raise
        return report, pdf
