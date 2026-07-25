from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime
from pathlib import Path

from .models import ComplianceReport, Submission


class Database:
    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_date TEXT NOT NULL,
                agency_code TEXT NOT NULL,
                agency_name TEXT NOT NULL,
                evaluator TEXT NOT NULL,
                received_at TEXT NOT NULL,
                completed_tasks INTEGER NOT NULL,
                total_tasks INTEGER NOT NULL,
                percentage REAL NOT NULL,
                evidence_count INTEGER NOT NULL,
                telegram_message_id INTEGER,
                telegram_document_id INTEGER,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(report_date, agency_code)
            );
            CREATE TABLE IF NOT EXISTS report_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_date TEXT NOT NULL,
                generated_at TEXT NOT NULL,
                total_agencies INTEGER NOT NULL,
                received_count INTEGER NOT NULL,
                missing_count INTEGER NOT NULL,
                compliance_rate REAL NOT NULL,
                submitted_json TEXT NOT NULL,
                missing_json TEXT NOT NULL,
                pdf_path TEXT,
                telegram_message_id INTEGER,
                status TEXT NOT NULL,
                error_message TEXT
            );
            """)

    def upsert_submission(self, item: Submission) -> None:
        with self.connect() as conn:
            conn.execute("""
            INSERT INTO submissions (
                report_date, agency_code, agency_name, evaluator, received_at,
                completed_tasks, total_tasks, percentage, evidence_count,
                telegram_message_id, telegram_document_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(report_date, agency_code) DO UPDATE SET
                agency_name=excluded.agency_name,
                evaluator=excluded.evaluator,
                received_at=excluded.received_at,
                completed_tasks=excluded.completed_tasks,
                total_tasks=excluded.total_tasks,
                percentage=excluded.percentage,
                evidence_count=excluded.evidence_count,
                telegram_message_id=COALESCE(excluded.telegram_message_id, submissions.telegram_message_id),
                telegram_document_id=COALESCE(excluded.telegram_document_id, submissions.telegram_document_id),
                updated_at=CURRENT_TIMESTAMP
            """, (
                item.report_date.isoformat(), item.agency_code, item.agency_name,
                item.evaluator, item.received_at.isoformat(), item.completed_tasks,
                item.total_tasks, item.percentage, item.evidence_count,
                item.telegram_message_id, item.telegram_document_id,
            ))

    def get_submissions(self, report_date: date) -> list[Submission]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM submissions WHERE report_date=? ORDER BY agency_code",
                (report_date.isoformat(),),
            ).fetchall()
        return [Submission(
            agency_code=r["agency_code"], agency_name=r["agency_name"], evaluator=r["evaluator"],
            report_date=date.fromisoformat(r["report_date"]), received_at=datetime.fromisoformat(r["received_at"]),
            completed_tasks=r["completed_tasks"], total_tasks=r["total_tasks"], percentage=r["percentage"],
            evidence_count=r["evidence_count"], telegram_message_id=r["telegram_message_id"],
            telegram_document_id=r["telegram_document_id"],
        ) for r in rows]

    def save_report(self, report: ComplianceReport, pdf_path: str | None, status: str,
                    telegram_message_id: int | None = None, error_message: str | None = None) -> None:
        with self.connect() as conn:
            conn.execute("""
            INSERT INTO report_history (
                report_date, generated_at, total_agencies, received_count, missing_count,
                compliance_rate, submitted_json, missing_json, pdf_path,
                telegram_message_id, status, error_message
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                report.report_date.isoformat(), report.generated_at.isoformat(), report.total_agencies,
                report.received_count, report.missing_count, report.compliance_rate,
                json.dumps([a.display_name for a in report.submitted_agencies], ensure_ascii=False),
                json.dumps([a.display_name for a in report.missing_agencies], ensure_ascii=False),
                pdf_path, telegram_message_id, status, error_message,
            ))
