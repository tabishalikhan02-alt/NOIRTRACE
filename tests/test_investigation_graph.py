
from app.investigation_graph import build_investigation_graph
from app.document_extractor import extract_application_fields
from app.verification_engine import verify_application_fields


def test_investigation_graph_processes_unattributed_credit():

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

    result = graph.invoke(initial_state)

    assert result["investigation_status"] == "completed"

    assert len(result["retrieved_evidence"]) == 1

    assert result["retrieved_evidence"][0]["evidence_id"] == (
        "APP-001-E006"
    )

    assert result["tool_calls"] == 1

    assert any(
        "10000" in fact
        for fact in result["established_facts"]
    )

    assert len(result["unknowns"]) > 0
