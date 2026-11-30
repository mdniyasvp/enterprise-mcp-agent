
from a2a_service.escalation_executor import (
    build_investigation_report,
)


SAMPLE_RECORDS = [
    {
        "employee_id": "EMP001",
        "total_leaves": 24,
        "used_leaves": 8,
        "remaining_leaves": 16,
    }
]


def test_detects_leave_discrepancy():
    report = build_investigation_report(
        employee_id="EMP001",
        reported_balance=12,
        records=SAMPLE_RECORDS,
    )

    assert "Official HR Balance: 16" in report
    assert "Reported Balance: 12" in report
    assert "Difference: 4" in report
    assert "Discrepancy detected" in report


def test_no_discrepancy():
    report = build_investigation_report(
        employee_id="EMP001",
        reported_balance=16,
        records=SAMPLE_RECORDS,
    )

    assert "Difference: 0" in report
    assert "No discrepancy found" in report


def test_unknown_employee():
    report = build_investigation_report(
        employee_id="EMP999",
        reported_balance=10,
        records=SAMPLE_RECORDS,
    )

    assert "Employee EMP999 was not found" in report
