
import pytest

from app.evidence_tools import retrieve_finding_evidence


@pytest.fixture
def finding():
    return {
        "finding_id": "FIND-001",
        "evidence_ids": ["E001", "E002"],
    }


@pytest.fixture
def evidence_references():
    return [
        {
            "evidence_id": "E001",
            "document_id": "DOC-001",
            "field_name": "full_name",
            "value": "Ananya Sharma",
        },
        {
            "evidence_id": "E002",
            "document_id": "DOC-002",
            "field_name": "net_monthly_salary",
            "value": 45000,
        },
        {
            "evidence_id": "E003",
            "document_id": "DOC-003",
            "field_name": "credit_transaction",
            "value": 10000,
        },
    ]


def test_retrieve_valid_evidence(finding, evidence_references):
    result = retrieve_finding_evidence(
        evidence_id="E001",
        finding=finding,
        evidence_references=evidence_references,
    )

    assert result["evidence_id"] == "E001"
    assert result["value"] == "Ananya Sharma"


def test_reject_evidence_outside_finding_scope(
    finding, evidence_references
):
    with pytest.raises(PermissionError):
        retrieve_finding_evidence(
            evidence_id="E003",
            finding=finding,
            evidence_references=evidence_references,
        )


def test_reject_missing_evidence_reference(finding):
    with pytest.raises(LookupError):
        retrieve_finding_evidence(
            evidence_id="E001",
            finding=finding,
            evidence_references=[],
        )


def test_reject_duplicate_evidence_references(
    finding, evidence_references
):
    duplicated_references = evidence_references + [
        evidence_references[0]
    ]

    with pytest.raises(ValueError):
        retrieve_finding_evidence(
            evidence_id="E001",
            finding=finding,
            evidence_references=duplicated_references,
        )


def test_retrieve_multiple_valid_evidence_references(
    finding, evidence_references
):
    results = [
        retrieve_finding_evidence(
            evidence_id=evidence_id,
            finding=finding,
            evidence_references=evidence_references,
        )
        for evidence_id in finding["evidence_ids"]
    ]

    retrieved_ids = [
        evidence["evidence_id"] for evidence in results
    ]

    assert retrieved_ids == ["E001", "E002"]
