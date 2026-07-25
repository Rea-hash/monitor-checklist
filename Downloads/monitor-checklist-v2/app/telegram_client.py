from __future__ import annotations

from pathlib import Path
import httpx
from .models import ComplianceReport


class TelegramClient:
    def __init__(self, token: str, chat_id: str) -> None:
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.chat_id = chat_id

    def _post(self, method: str, **kwargs) -> dict:
        response = httpx.post(f"{self.base_url}/{method}", timeout=60, **kwargs)
        response.raise_for_status()
        payload = response.json()
        if not payload.get("ok"):
            raise RuntimeError(f"Telegram rechazó la solicitud: {payload}")
        return payload["result"]

    def send_text(self, text: str) -> int:
        result = self._post("sendMessage", data={"chat_id": self.chat_id, "text": text})
        return int(result["message_id"])

    def send_document(self, path: Path, caption: str) -> int:
        with path.open("rb") as fh:
            result = self._post("sendDocument", data={"chat_id": self.chat_id, "caption": caption},
                                files={"document": (path.name, fh, "application/pdf")})
        return int(result["message_id"])

    def send_uploaded_pdf(self, content: bytes, filename: str, caption: str) -> int:
        result = self._post("sendDocument", data={"chat_id": self.chat_id, "caption": caption},
                            files={"document": (filename, content, "application/pdf")})
        return int(result["message_id"])

    def send_daily_report(self, report: ComplianceReport, path: Path) -> int:
        caption = (f"📋 {report.report_date.strftime('%d/%m/%Y')}\n"
                   f"✅ Reportaron: {report.received_count}/{report.total_agencies}\n"
                   f"❌ Faltantes: {report.missing_count}\n"
                   f"📊 Cumplimiento: {report.compliance_rate:.1f}%")
        return self.send_document(path, caption)
