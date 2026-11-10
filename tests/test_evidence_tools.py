
import pytest

from app.evidence_tools import retrieve_finding_evidence
from app.document_extractor import extract_application_fields
from app.verification_engine import verify_application_fields


def test_retrieve_evidence_associated_with_finding():
    extracted = extract_application_fields("APP-001")

    findings = verify_application_fields(extracted)

    finding = next(
        finding
        for finding in findings
        if finding.finding_type == "unattributed_credit"
    )

    evidence = retrieve_finding_evidence(
        evidence_id="APP-001-E006",
        finding=finding,
        evidence_references=extracted["evidence_references"],
    )

    assert evidence["evidence_id"] == "APP-001-E006"
    assert evidence["field_name"] == "credit_transaction"
    assert evidence["extracted_value"] == "10000"


def test_reject_evidence_not_associated_with_finding():
    finding = {
        "finding_type": "unattributed_credit",
        "evidence_ids": ["APP-001-E006"],
    }

    with pytest.raises(PermissionError):
        retrieve_finding_evidence(
            evidence_id="APP-001-E001",
            finding=finding,
            evidence_references=[],
        )


def test_raise_error_when_evidence_does_not_exist():
    finding = {
        "finding_type": "unattributed_credit",
        "evidence_ids": ["APP-001-E006"],
    }

    with pytest.raises(LookupError):
        retrieve_finding_evidence(
            evidence_id="APP-001-E006",
            finding=finding,
            evidence_references=[],
        )
