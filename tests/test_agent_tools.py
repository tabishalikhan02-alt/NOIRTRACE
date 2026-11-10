
import pytest

from app.agent_tools import create_evidence_retrieval_tool
from app.document_extractor import extract_application_fields
from app.verification_engine import verify_application_fields


def test_agent_tool_retrieves_allowed_evidence():
    extracted = extract_application_fields("APP-001")

    findings = verify_application_fields(extracted)

    finding = next(
        finding
        for finding in findings
        if finding.finding_type == "unattributed_credit"
    )

    evidence_tool = create_evidence_retrieval_tool(
        finding=finding.model_dump(),
        evidence_references=extracted["evidence_references"],
    )

    result = evidence_tool.invoke({
        "evidence_id": "APP-001-E006"
    })

    assert result["evidence_id"] == "APP-001-E006"
    assert result["extracted_value"] == "10000"


def test_agent_tool_rejects_unauthorized_evidence():
    finding = {
        "finding_type": "unattributed_credit",
        "evidence_ids": ["APP-001-E006"],
    }

    evidence_tool = create_evidence_retrieval_tool(
        finding=finding,
        evidence_references=[],
    )

    with pytest.raises(PermissionError):
        evidence_tool.invoke({
            "evidence_id": "APP-001-E001"
        })
