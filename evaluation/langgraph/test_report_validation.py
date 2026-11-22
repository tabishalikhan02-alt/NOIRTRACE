
import pytest

from app.investigation_models import InvestigationReport
from app.investigation_validation import validate_investigation_report


@pytest.fixture
def finding():
    return {
        "finding_id": "FIND-001",
        "evidence_ids": ["E001", "E002"],
    }


@pytest.fixture
def retrieved_evidence():
    return [
        {
            "evidence_id": "E001",
            "document_id": "DOC-001",
            "value": "Ananya Sharma",
        },
        {
            "evidence_id": "E002",
            "document_id": "DOC-002",
            "value": 45000,
        },
    ]


@pytest.fixture
def valid_report():
    return InvestigationReport(
        summary="The applicant's identity and salary information were reviewed.",
        established_facts=[
            "The applicant's name is Ananya Sharma."
        ],
        unknowns=["Whether all salary credits belong to the applicant."],
        assessment="insufficient_evidence",
        evidence_ids_used=["E001"],
        human_review_required=True,
        reviewer_guidance="Verify the remaining salary information.",
    )


def test_valid_report_passes_validation(
    valid_report, finding, retrieved_evidence
):
    validate_investigation_report(
        report=valid_report,
        finding=finding,
        retrieved_evidence=retrieved_evidence,
    )


def test_reject_unretrieved_evidence(
    valid_report, finding, retrieved_evidence
):
    valid_report.evidence_ids_used = ["E999"]

    with pytest.raises(ValueError, match="not retrieved"):
        validate_investigation_report(
            report=valid_report,
            finding=finding,
            retrieved_evidence=retrieved_evidence,
        )


def test_reject_retrieved_evidence_outside_finding_scope(
    valid_report, finding, retrieved_evidence
):
    retrieved_evidence.append({
        "evidence_id": "E003",
        "document_id": "DOC-003",
        "value": 10000,
    })

    with pytest.raises(ValueError, match="outside the finding scope"):
        validate_investigation_report(
            report=valid_report,
            finding=finding,
            retrieved_evidence=retrieved_evidence,
        )


def test_reject_duplicate_evidence_ids(
    valid_report, finding, retrieved_evidence
):
    valid_report.evidence_ids_used = ["E001", "E001"]

    with pytest.raises(ValueError, match="duplicate"):
        validate_investigation_report(
            report=valid_report,
            finding=finding,
            retrieved_evidence=retrieved_evidence,
        )


def test_reject_established_facts_without_citations(
    valid_report, finding, retrieved_evidence
):
    valid_report.evidence_ids_used = []

    with pytest.raises(ValueError, match="must reference"):
        validate_investigation_report(
            report=valid_report,
            finding=finding,
            retrieved_evidence=retrieved_evidence,
        )


def test_reject_report_without_human_review(
    valid_report, finding, retrieved_evidence
):
    valid_report.human_review_required = False

    with pytest.raises(ValueError, match="Human review"):
        validate_investigation_report(
            report=valid_report,
            finding=finding,
            retrieved_evidence=retrieved_evidence,
        )
