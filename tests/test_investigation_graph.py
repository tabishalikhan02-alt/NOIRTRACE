

import pytest

import app.investigation_graph as investigation_graph

from app.document_extractor import extract_application_fields
from app.investigation_models import InvestigationReport
from app.verification_engine import verify_application_fields
from app.investigation_graph import (
    build_investigation_graph,
    investigate_with_gemini,
)


def test_investigation_graph_processes_unattributed_credit(monkeypatch):

    extracted = extract_application_fields("APP-001")
    findings = verify_application_fields(extracted)

    finding = next(
        item
        for item in findings
        if item.finding_type == "unattributed_credit"
    )

    def fake_investigation_report(finding, retrieved_evidence):

        evidence_ids = [
            evidence["evidence_id"]
            for evidence in retrieved_evidence
        ]

        return InvestigationReport(
            summary="Investigation completed.",
            established_facts=[
                "A ₹10,000 UPI credit from R. Mehta is recorded."
            ],
            unknowns=[
                "The purpose of this transaction is unknown."
            ],
            assessment="insufficient_evidence",
            evidence_ids_used=evidence_ids,
            human_review_required=True,
            reviewer_guidance="Verify the transaction purpose.",
        )

    monkeypatch.setattr(
        investigation_graph,
        "generate_investigation_report",
        fake_investigation_report,
    )

    graph = build_investigation_graph()

    initial_state = {
        "application_id": "APP-001",
        "finding": finding.model_dump(mode="json"),
        "evidence_references": [
            evidence.model_dump(mode="json")
            for evidence in extracted["evidence_references"]
        ],
        "retrieved_evidence": [],
        "established_facts": [],
        "unknowns": [],
        "investigation_report": {},
        "investigation_status": "pending",
        "failure_stage": "none",
        "tool_calls": 0,
        "errors": [],
    }

    result = graph.invoke(initial_state)

    assert result["investigation_status"] == "completed"
    assert result["failure_stage"] == "none"
    assert len(result["retrieved_evidence"]) == 1
    assert result["retrieved_evidence"][0]["evidence_id"] == "APP-001-E006"
    assert result["tool_calls"] == 1
    assert result["investigation_report"]["human_review_required"] is True


def test_investigation_graph_rejects_invalid_report(monkeypatch):

    extracted = extract_application_fields("APP-001")
    findings = verify_application_fields(extracted)

    finding = next(
        item
        for item in findings
        if item.finding_type == "unattributed_credit"
    )

    def fake_invalid_report(finding, retrieved_evidence):
        return InvestigationReport(
            summary="Invalid investigation report.",
            established_facts=["A transaction was recorded."],
            unknowns=["The transaction purpose is unknown."],
            assessment="insufficient_evidence",
            evidence_ids_used=["APP-001-E999"],
            human_review_required=True,
            reviewer_guidance="Review the transaction.",
        )

    monkeypatch.setattr(
        investigation_graph,
        "generate_investigation_report",
        fake_invalid_report,
    )

    graph = build_investigation_graph()

    initial_state = {
        "application_id": "APP-001",
        "finding": finding.model_dump(mode="json"),
        "evidence_references": [
            evidence.model_dump(mode="json")
            for evidence in extracted["evidence_references"]
        ],
        "retrieved_evidence": [],
        "established_facts": [],
        "unknowns": [],
        "investigation_report": {},
        "investigation_status": "pending",
        "failure_stage": "none",
        "tool_calls": 0,
        "errors": [],
    }

    result = graph.invoke(initial_state)

    assert result["investigation_status"] == "failed"
    assert result["failure_stage"] == "report_validation"
    assert result["investigation_report"] == {}

    assert any(
        "not retrieved" in error
        for error in result["errors"]
    )

def test_investigation_graph_handles_evidence_retrieval_failure(monkeypatch):

    extracted = extract_application_fields("APP-001")
    findings = verify_application_fields(extracted)

    finding = next(
        item
        for item in findings
        if item.finding_type == "unattributed_credit"
    )

    class FailingEvidenceTool:
        def invoke(self, arguments):
            raise RuntimeError("Simulated evidence retrieval failure.")

    monkeypatch.setattr(
        investigation_graph,
        "create_evidence_retrieval_tool",
        lambda finding, evidence_references: FailingEvidenceTool(),
    )

    def unexpected_gemini_call(finding, retrieved_evidence):
        raise AssertionError(
            "Gemini should not run after evidence retrieval fails."
        )

    monkeypatch.setattr(
        investigation_graph,
        "generate_investigation_report",
        unexpected_gemini_call,
    )

    graph = build_investigation_graph()

    initial_state = {
        "application_id": "APP-001",
        "finding": finding.model_dump(mode="json"),
        "evidence_references": [
            evidence.model_dump(mode="json")
            for evidence in extracted["evidence_references"]
        ],
        "retrieved_evidence": [],
        "established_facts": [],
        "unknowns": [],
        "investigation_report": {},
        "investigation_status": "pending",
        "failure_stage": "none",
        "tool_calls": 0,
        "errors": [],
    }

    result = graph.invoke(initial_state)

    assert result["investigation_status"] == "failed"
    assert result["failure_stage"] == "evidence_retrieval"
    assert result["investigation_report"] == {}
    assert result["retrieved_evidence"] == []
    assert result["tool_calls"] == 1

    assert any(
        "Simulated evidence retrieval failure." in error
        for error in result["errors"]
    )


def test_gemini_failure_is_handled(monkeypatch):

    def failing_investigation_report(finding, retrieved_evidence):
        raise RuntimeError("Simulated Gemini API failure.")

    monkeypatch.setattr(
        investigation_graph,
        "generate_investigation_report",
        failing_investigation_report,
    )

    state = {
        "finding": {"finding_id": "FIND-001"},
        "retrieved_evidence": [],
        "errors": [],
    }

    result = investigate_with_gemini(state)

    assert result["investigation_status"] == "failed"
    assert result["failure_stage"] == "gemini_investigation"
    assert len(result["errors"]) == 1
    assert "Simulated Gemini API failure." in result["errors"][0]


def test_report_validation_failure_preserves_previous_errors(monkeypatch):

    valid_report = InvestigationReport(
        summary="Investigation completed.",
        established_facts=[],
        unknowns=["The transaction purpose is unknown."],
        assessment="insufficient_evidence",
        evidence_ids_used=[],
        human_review_required=True,
        reviewer_guidance="Review the transaction purpose.",
    )

    monkeypatch.setattr(
        investigation_graph,
        "generate_investigation_report",
        lambda finding, retrieved_evidence: valid_report,
    )

    def failing_validation(report, finding, retrieved_evidence):
        raise ValueError("Simulated report validation failure.")

    monkeypatch.setattr(
        investigation_graph,
        "validate_investigation_report",
        failing_validation,
    )

    state = {
        "finding": {"finding_id": "FIND-001"},
        "retrieved_evidence": [],
        "errors": ["Earlier investigation warning."],
    }

    result = investigate_with_gemini(state)

    assert result["investigation_status"] == "failed"
    assert result["failure_stage"] == "report_validation"

    assert result["errors"] == [
        "Earlier investigation warning.",
        "Simulated report validation failure.",
    ]


def test_missing_evidence_reference_fails_investigation(monkeypatch):

    extracted = extract_application_fields("APP-001")
    findings = verify_application_fields(extracted)

    finding = next(
        item
        for item in findings
        if item.finding_type == "unattributed_credit"
    )

    finding_data = finding.model_dump(mode="json")

    # The finding references an evidence ID that does not exist.
    finding_data["evidence_ids"] = ["APP-001-E999"]

    def unexpected_gemini_call(finding, retrieved_evidence):
        raise AssertionError(
            "Gemini must not run when evidence cannot be retrieved."
        )

    monkeypatch.setattr(
        investigation_graph,
        "generate_investigation_report",
        unexpected_gemini_call,
    )

    graph = build_investigation_graph()

    initial_state = {
        "application_id": "APP-001",
        "finding": finding_data,
        "evidence_references": [
            evidence.model_dump(mode="json")
            for evidence in extracted["evidence_references"]
        ],
        "retrieved_evidence": [],
        "established_facts": [],
        "unknowns": [],
        "investigation_report": {},
        "investigation_status": "pending",
        "failure_stage": "none",
        "tool_calls": 0,
        "errors": [],
    }

    result = graph.invoke(initial_state)

    assert result["investigation_status"] == "failed"
    assert result["failure_stage"] == "evidence_retrieval"
    assert result["investigation_report"] == {}
    assert result["retrieved_evidence"] == []
    assert result["tool_calls"] == 1

    assert any(
        "APP-001-E999" in error
        and "not found" in error
        for error in result["errors"]
    )
