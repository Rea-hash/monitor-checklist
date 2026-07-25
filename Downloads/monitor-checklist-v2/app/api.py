from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path
import re

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .agencies import find_agency, load_agencies, normalize_code
from .config import get_settings
from .database import Database
from .models import Submission
from .scheduler import build_scheduler
from .telegram_client import TelegramClient

LOGGER = logging.getLogger(__name__)
settings = get_settings()
db = Database(settings.database_path)
telegram = TelegramClient(settings.telegram_bot_token, settings.telegram_chat_id)
agencies = load_agencies(settings.agencies_file)


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = build_scheduler(settings)
    scheduler.start()
    app.state.scheduler = scheduler
    yield
    scheduler.shutdown(wait=False)


app = FastAPI(title="Monitor Checklist D1 API", version="2.0.0", lifespan=lifespan)
if settings.allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.allowed_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )


def _verify_key(value: str | None) -> None:
    if settings.ingest_api_key and value != settings.ingest_api_key:
        raise HTTPException(status_code=401, detail="API key inválida")


def _safe_filename(name: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9._-]", "_", Path(name).name)
    return stem[:150] or "reporte.pdf"


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "monitor-checklist-d1", "agencies": len(agencies)}


@app.post("/api/v1/reports")
async def receive_report(
    agency_code: str = Form(...),
    evaluator: str = Form(...),
    report_date: date = Form(...),
    completed_tasks: int = Form(...),
    total_tasks: int = Form(...),
    percentage: float = Form(...),
    evidence_count: int = Form(...),
    pdf: UploadFile | None = File(default=None),
    x_api_key: str | None = Header(default=None),
) -> dict:
    _verify_key(x_api_key)
    agency = find_agency(agencies, normalize_code(agency_code))
    if agency is None:
        raise HTTPException(status_code=422, detail="La agencia no existe en el catálogo")
    if not evaluator.strip():
        raise HTTPException(status_code=422, detail="Evaluador obligatorio")
    if total_tasks <= 0 or not (0 <= completed_tasks <= total_tasks):
        raise HTTPException(status_code=422, detail="Progreso inválido")
    if not (0 <= percentage <= 100) or evidence_count < 0:
        raise HTTPException(status_code=422, detail="Porcentaje o evidencias inválidos")

    received_at = datetime.now(settings.timezone)
    text = ("📋 REPORTE OPERATIVO DIARIO\n\n"
            f"🏢 Agencia: {agency.display_name}\n"
            f"👤 Evaluador: {evaluator.strip()}\n"
            f"📅 Fecha: {report_date.isoformat()}\n"
            f"✅ Progreso: {completed_tasks}/{total_tasks} Tareas ({percentage:.0f}%)\n"
            f"📸 Evidencias: {evidence_count} fotografías adjuntadas.\n\n"
            "⚡ Enviado automáticamente desde el Gestor de Agencia y Showroom de Ventas.")

    document_message_id = None
    text_message_id = None
    if pdf is not None:
        content = await pdf.read()
        if len(content) > settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail="El PDF excede el tamaño permitido")
        if content and not content.startswith(b"%PDF"):
            raise HTTPException(status_code=415, detail="El archivo no parece ser un PDF")
        if content:
            document_message_id = telegram.send_uploaded_pdf(content, _safe_filename(pdf.filename or "reporte.pdf"), text)
    else:
        text_message_id = telegram.send_text(text)

    submission = Submission(
        agency_code=agency.code, agency_name=agency.name, evaluator=evaluator.strip(),
        report_date=report_date, received_at=received_at, completed_tasks=completed_tasks,
        total_tasks=total_tasks, percentage=percentage, evidence_count=evidence_count,
        telegram_message_id=text_message_id, telegram_document_id=document_message_id,
    )
    db.upsert_submission(submission)
    LOGGER.info("Reporte registrado: %s para %s", agency.display_name, report_date)
    return {"ok": True, "agency": agency.display_name, "date": report_date.isoformat(),
            "telegram_message_id": document_message_id or text_message_id}
