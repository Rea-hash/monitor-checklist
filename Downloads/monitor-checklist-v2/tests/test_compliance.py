from datetime import date, datetime, timezone
from app.compliance import build_compliance_report
from app.models import Agency, Submission


def test_build_compliance_report():
    agencies = (Agency("121", "Chalco-Cuautzingo"), Agency("123", "Chalco-Mixquic"))
    submission = Submission("121", "Chalco-Cuautzingo", "Manuel", date(2026, 7, 25),
                            datetime.now(timezone.utc), 13, 13, 100, 13)
    report = build_compliance_report(agencies, [submission], date(2026, 7, 25), datetime.now(timezone.utc))
    assert report.received_count == 1
    assert report.missing_count == 1
    assert report.compliance_rate == 50
