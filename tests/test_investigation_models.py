
from app.investigation_models import InvestigationReport


def test_valid_investigation_report():
    report = InvestigationReport(
        summary="An additional credit requires investigation.",
        established_facts=[
            "A ₹10,000 UPI credit appears in the bank statement."
        ],
        unknowns=[
            "The relationship between the credit and salary is unknown."
        ],
        assessment="supported_discrepancy",
        evidence_ids_used=["APP-001-E006"],
        human_review_required=True,
        reviewer_guidance="Verify the source and purpose of the UPI credit.",
    )

    assert report.human_review_required is True
    assert report.assessment == "supported_discrepancy"
    assert "APP-001-E006" in report.evidence_ids_used


def test_report_rejects_invalid_assessment():
    try:
        InvestigationReport(
            summary="Test",
            established_facts=[],
            unknowns=[],
            assessment="approve_loan",
            evidence_ids_used=[],
            human_review_required=True,
            reviewer_guidance="Review the application.",
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid assessment should be rejected.")
