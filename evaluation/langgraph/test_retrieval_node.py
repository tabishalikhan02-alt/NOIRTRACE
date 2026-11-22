
import pytest

from app.investigation_graph import retrieve_evidence_node


@pytest.fixture
def base_state():
    return {
        "application_id": "APP-001",
        "finding": {
            "finding_id": "FIND-001",
            "evidence_ids": ["E001", "E002"],
        },
        "evidence_references": [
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
        ],
        "retrieved_evidence": [],
        "established_facts": [],
        "unknowns": [],
        "investigation_report": {},
        "investigation_status": "in_progress",
        "failure_stage": "none",
        "tool_calls": 0,
        "errors": [],
    }


def test_retrieve_all_valid_evidence(base_state):
    result = retrieve_evidence_node(base_state)

    retrieved_ids = [
        evidence["evidence_id"]
        for evidence in result["retrieved_evidence"]
    ]

    assert retrieved_ids == ["E001", "E002"]
    assert result["tool_calls"] == 2
    assert result["failure_stage"] == "none"


def test_retrieval_failure_sets_failed_status(base_state):
    base_state["finding"]["evidence_ids"] = ["E999"]

    result = retrieve_evidence_node(base_state)

    assert result["investigation_status"] == "failed"
    assert result["failure_stage"] == "evidence_retrieval"


def test_retrieval_failure_records_error(base_state):
    base_state["finding"]["evidence_ids"] = ["E999"]

    result = retrieve_evidence_node(base_state)

    assert len(result["errors"]) == 1
    assert "E999" in result["errors"][0]


def test_retrieval_stops_after_first_failure(base_state):
    base_state["finding"]["evidence_ids"] = [
        "E001",
        "E999",
        "E002",
    ]

    result = retrieve_evidence_node(base_state)

    assert result["tool_calls"] == 2

    retrieved_ids = [
        evidence["evidence_id"]
        for evidence in result["retrieved_evidence"]
    ]

    assert retrieved_ids == ["E001"]
