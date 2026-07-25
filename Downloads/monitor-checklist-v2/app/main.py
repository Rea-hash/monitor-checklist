from __future__ import annotations

import argparse
from datetime import date
import uvicorn
from .config import get_settings
from .logging_setup import configure_logging
from .report_service import DailyReportService


def main() -> None:
    parser = argparse.ArgumentParser(description="Monitor Checklist D1 sin Firebase")
    parser.add_argument("--run-now", action="store_true", help="Genera el reporte diario ahora")
    parser.add_argument("--date", type=date.fromisoformat, help="Fecha YYYY-MM-DD")
    parser.add_argument("--no-send", action="store_true", help="No enviar a Telegram")
    args = parser.parse_args()
    settings = get_settings()
    configure_logging(settings.logs_dir)
    if args.run_now:
        DailyReportService(settings).run(args.date, send=not args.no_send)
    else:
        uvicorn.run("app.api:app", host=settings.api_host, port=settings.api_port, reload=False)
