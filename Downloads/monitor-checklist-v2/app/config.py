from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Falta la variable obligatoria {name} en .env")
    return value


def _path(name: str, default: str) -> Path:
    value = os.getenv(name, default).strip()
    path = Path(value)
    return path if path.is_absolute() else BASE_DIR / path


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    telegram_chat_id: str
    report_time: str
    timezone_name: str
    pdf_title: str
    database_path: Path
    agencies_file: Path
    reports_dir: Path
    logs_dir: Path
    api_host: str
    api_port: int
    allowed_origins: tuple[str, ...]
    ingest_api_key: str | None
    max_upload_mb: int

    @property
    def timezone(self) -> ZoneInfo:
        return ZoneInfo(self.timezone_name)

    @property
    def report_hour_minute(self) -> tuple[int, int]:
        try:
            hour, minute = map(int, self.report_time.split(":"))
        except ValueError as exc:
            raise RuntimeError("REPORT_TIME debe usar formato HH:MM") from exc
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise RuntimeError("REPORT_TIME inválido")
        return hour, minute


def get_settings() -> Settings:
    origins = tuple(x.strip() for x in os.getenv("ALLOWED_ORIGINS", "").split(",") if x.strip())
    settings = Settings(
        telegram_bot_token=_required("TELEGRAM_BOT_TOKEN"),
        telegram_chat_id=_required("TELEGRAM_CHAT_ID"),
        report_time=os.getenv("REPORT_TIME", "21:00").strip(),
        timezone_name=os.getenv("TIMEZONE", "America/Mexico_City").strip(),
        pdf_title=os.getenv("PDF_TITLE", "Reporte Operativo Diario D1").strip(),
        database_path=_path("DATABASE_PATH", "data/monitor.db"),
        agencies_file=_path("AGENCIES_FILE", "data/agencias.xlsx"),
        reports_dir=_path("REPORTS_DIR", "reports"),
        logs_dir=_path("LOGS_DIR", "logs"),
        api_host=os.getenv("API_HOST", "0.0.0.0").strip(),
        api_port=int(os.getenv("API_PORT", "8000")),
        allowed_origins=origins,
        ingest_api_key=os.getenv("INGEST_API_KEY", "").strip() or None,
        max_upload_mb=int(os.getenv("MAX_UPLOAD_MB", "15")),
    )
    settings.report_hour_minute
    settings.timezone
    return settings
