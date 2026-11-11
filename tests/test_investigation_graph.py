
from app.investigation_graph import build_investigation_graph
from app.document_extractor import extract_application_fields
from app.verification_engine import verify_application_fields
from app.investigation_models import InvestigationReport
import app.investigation_graph as investigation_graph


def test_investigation_graph_processes_unattributed_credit(monkeypatch):

    extracted = extract_application_fields("APP-001")

    findings = verify_application_fields(extracted)

    finding = next(
        finding
        for finding in findings
        if finding.finding_type == "unattributed_credit"
    )

    graph = build_investigation_graph()

    initial_state = {
        "application_id": "APP-001",
        "finding": finding.model_dump(),
        "evidence_references": [
            evidence.model_dump()
            for evidence in extracted["evidence_references"]
        ],
        "retrieved_evidence": [],
        "established_facts": [],
        "unknowns": [],
        "investigation_status": "pending",
        "tool_calls": 0,
        "errors": [],
    }

    def fake_investigation_report(finding, retrieved_evidence):
        return InvestigationReport(
            summary="A credit transaction of ₹10,000 requires investigation.",
            established_facts=[
                "A credit transaction of ₹10,000 occurred on 10-09-2026."
            ],
            unknowns=[
                "The relationship between this credit and salary is unknown."
            ],
            assessment="supported_discrepancy",
            evidence_ids_used=["APP-001-E006"],
            human_review_required=True,
            reviewer_guidance="Verify the source of the transaction.",
        )

    monkeypatch.setattr(
        investigation_graph,
        "generate_investigation_report",
        fake_investigation_report,
    )

    result = graph.invoke(initial_state)

    assert result["investigation_status"] == "completed"

    assert len(result["retrieved_evidence"]) == 1

    assert result["retrieved_evidence"][0]["evidence_id"] == (
        "APP-001-E006"
    )

    assert result["tool_calls"] == 1

    assert any(
        "10,000" in fact or "10000" in fact
        for fact in result["established_facts"]
    )

    assert result["investigation_report"]["human_review_required"] is True

    assert "APP-001-E006" in (
        result["investigation_report"]["evidence_ids_used"]
    )

    assert len(result["unknowns"]) > 0

