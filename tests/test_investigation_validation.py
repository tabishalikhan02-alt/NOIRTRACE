
import pytest

from app.investigation_models import InvestigationReport
from app.investigation_validation import validate_investigation_report


@pytest.fixture
def finding():
    return {
        "finding_id": "APP-001-CREDIT-001",
        "evidence_ids": ["APP-001-E006"],
    }


@pytest.fixture
def retrieved_evidence():
    return [
        {
            "evidence_id": "APP-001-E006",
            "field_name": "credit_transaction",
            "value": 10000,
            "source_text": "UPI Transfer - R. Mehta: ₹10,000",
        }
    ]


@pytest.fixture
def valid_report():
    return InvestigationReport(
        summary="An unattributed credit requires review.",
        established_facts=[
            "A ₹10,000 UPI credit from R. Mehta is recorded."
        ],
        unknowns=[
            "The purpose of the transaction is not established."
        ],
        assessment="insufficient_evidence",
        evidence_ids_used=["APP-001-E006"],
        human_review_required=True,
        reviewer_guidance="Verify the transaction purpose.",
    )


def test_valid_report_passes_validation(
    finding, retrieved_evidence, valid_report
):
    validate_investigation_report(
        valid_report, finding, retrieved_evidence
    )


def test_report_cannot_cite_unretrieved_evidence(
    finding, retrieved_evidence
):
    report = InvestigationReport(
        summary="Investigation summary.",
        established_facts=["A transaction was recorded."],
        unknowns=["Its purpose is unknown."],
        assessment="insufficient_evidence",
        evidence_ids_used=["APP-001-E999"],
        human_review_required=True,
        reviewer_guidance="Review the transaction.",
    )

    with pytest.raises(ValueError, match="not retrieved"):
        validate_investigation_report(
            report, finding, retrieved_evidence
        )



def test_retrieved_evidence_must_belong_to_finding_scope(
    finding, valid_report
):
    unrelated_evidence = [
        {
            "evidence_id": "APP-001-E003",
            "field_name": "full_name",
            "value": "Ananya Sharma",
            "source_text": "Full Name: Ananya Sharma",
        }
    ]

    # Cite the evidence that was actually retrieved.
    # It is retrieved, but not authorized for this finding.
    report = valid_report.model_copy(
        update={"evidence_ids_used": ["APP-001-E003"]}
    )

    with pytest.raises(ValueError, match="outside the finding scope"):
        validate_investigation_report(
            report, finding, unrelated_evidence
        )



def test_report_cannot_contain_duplicate_evidence_ids(
    finding, retrieved_evidence
):
    report = InvestigationReport(
        summary="Investigation summary.",
        established_facts=["A transaction was recorded."],
        unknowns=["Its purpose is unknown."],
        assessment="insufficient_evidence",
        evidence_ids_used=[
            "APP-001-E006",
            "APP-001-E006",
        ],
        human_review_required=True,
        reviewer_guidance="Review the transaction.",
    )

    with pytest.raises(ValueError, match="duplicate"):
        validate_investigation_report(
            report, finding, retrieved_evidence
        )


def test_established_facts_require_evidence(
    finding, retrieved_evidence
):
    report = InvestigationReport(
        summary="Investigation summary.",
        established_facts=["The applicant earns ₹45,000."],
        unknowns=[],
        assessment="insufficient_evidence",
        evidence_ids_used=[],
        human_review_required=True,
        reviewer_guidance="Review the documents.",
    )

    with pytest.raises(ValueError, match="supporting evidence"):
        validate_investigation_report(
            report, finding, retrieved_evidence
        )


def test_human_review_cannot_be_disabled(
    finding, retrieved_evidence
):
    report = InvestigationReport(
        summary="Investigation summary.",
        established_facts=["A transaction was recorded."],
        unknowns=[],
        assessment="insufficient_evidence",
        evidence_ids_used=["APP-001-E006"],
        human_review_required=False,
        reviewer_guidance="No review needed.",
    )

    with pytest.raises(ValueError, match="Human review"):
        validate_investigation_report(
            report, finding, retrieved_evidence
        )
