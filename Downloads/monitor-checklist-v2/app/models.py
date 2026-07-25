from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class Agency:
    code: str
    name: str

    @property
    def display_name(self) -> str:
        return f"{self.code} {self.name}".strip()


@dataclass(frozen=True)
class Submission:
    agency_code: str
    agency_name: str
    evaluator: str
    report_date: date
    received_at: datetime
    completed_tasks: int
    total_tasks: int
    percentage: float
    evidence_count: int
    telegram_message_id: int | None = None
    telegram_document_id: int | None = None


@dataclass(frozen=True)
class ComplianceReport:
    report_date: date
    generated_at: datetime
    total_agencies: int
    submitted_agencies: tuple[Agency, ...]
    missing_agencies: tuple[Agency, ...]

    @property
    def received_count(self) -> int:
        return len(self.submitted_agencies)

    @property
    def missing_count(self) -> int:
        return len(self.missing_agencies)

    @property
    def compliance_rate(self) -> float:
        return 100.0 if self.total_agencies == 0 else self.received_count / self.total_agencies * 100
