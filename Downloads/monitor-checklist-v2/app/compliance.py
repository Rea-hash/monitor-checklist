from datetime import date, datetime
from .models import Agency, ComplianceReport, Submission


def build_compliance_report(agencies: tuple[Agency, ...], submissions: list[Submission],
                            report_date: date, generated_at: datetime) -> ComplianceReport:
    submitted_codes = {s.agency_code for s in submissions}
    submitted = tuple(a for a in agencies if a.code in submitted_codes)
    missing = tuple(a for a in agencies if a.code not in submitted_codes)
    return ComplianceReport(report_date, generated_at, len(agencies), submitted, missing)
