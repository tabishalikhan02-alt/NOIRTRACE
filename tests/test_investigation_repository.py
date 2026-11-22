from app.investigation_repository import InvestigationRepository
from app.investigation_models import InvestigationReport


def test_save_and_retrieve_failed_result(tmp_path):
    repository = InvestigationRepository(
        str(tmp_path / "test.db")
    )

    result = {
        "finding_id": "F-TEST-001",
        "application_id": "APP-TEST-001",
        "investigation_status": "failed",
        "investigation_report": None,
        "retrieved_evidence": [],
        "tool_calls": 0,
        "errors": ["Synthetic test error"],
        "failure_stage": "graph_execution",
    }

    repository.save_result(result)

    retrieved = repository.get_results("APP-TEST-001")

    assert len(retrieved) == 1
    assert retrieved[0]["finding_id"] == "F-TEST-001"
    assert retrieved[0]["investigation_status"] == "failed"
    assert retrieved[0]["investigation_report"] is None
    assert retrieved[0]["errors"] == ["Synthetic test error"]

def test_save_and_retrieve_successful_result(tmp_path):
    repository = InvestigationRepository(
        str(tmp_path / "test.db")
    )

    report = InvestigationReport(
        summary="A salary discrepancy was identified.",
        established_facts=[
            "The salary slip declares a net salary of 45000."
        ],
        unknowns=[
            "The source of the additional credit is unverified."
        ],
        assessment="supported_discrepancy",
        evidence_ids_used=["E001", "E002"],
        human_review_required=True,
        reviewer_guidance="Review the salary discrepancy.",
    )

    result = {
        "finding_id": "F-TEST-002",
        "application_id": "APP-TEST-002",
        "investigation_status": "completed",
        "investigation_report": report,
        "retrieved_evidence": [
            {"evidence_id": "E001"},
            {"evidence_id": "E002"},
        ],
        "tool_calls": 2,
        "errors": [],
        "failure_stage": "none",
    }

    repository.save_result(result)

    retrieved = repository.get_results("APP-TEST-002")

    assert len(retrieved) == 1

    saved_report = retrieved[0]["investigation_report"]

    assert isinstance(saved_report, InvestigationReport)
    assert saved_report.assessment == "supported_discrepancy"
    assert saved_report.evidence_ids_used == ["E001", "E002"]
    assert saved_report.human_review_required is True

    assert retrieved[0]["tool_calls"] == 2
    assert retrieved[0]["retrieved_evidence"] == result["retrieved_evidence"]

def test_save_result_updates_existing_finding(tmp_path):
    repository = InvestigationRepository(
        str(tmp_path / "test.db")
    )

    first_result = {
        "finding_id": "F-TEST-003",
        "application_id": "APP-TEST-003",
        "investigation_status": "failed",
        "investigation_report": None,
        "retrieved_evidence": [],
        "tool_calls": 0,
        "errors": ["Initial investigation failed."],
        "failure_stage": "gemini_investigation",
    }

    repository.save_result(first_result)

    updated_result = {
        "finding_id": "F-TEST-003",
        "application_id": "APP-TEST-003",
        "investigation_status": "failed",
        "investigation_report": None,
        "retrieved_evidence": [],
        "tool_calls": 1,
        "errors": ["Second investigation failed."],
        "failure_stage": "report_validation",
    }

    repository.save_result(updated_result)

    retrieved = repository.get_results("APP-TEST-003")

    assert len(retrieved) == 1
    assert retrieved[0]["finding_id"] == "F-TEST-003"
    assert retrieved[0]["tool_calls"] == 1
    assert retrieved[0]["errors"] == ["Second investigation failed."]
    assert retrieved[0]["failure_stage"] == "report_validation"