
import app.application_service as application_service
import app.investigation_graph as investigation_graph

from app.investigation_models import InvestigationReport


def test_process_application_investigates_all_findings(monkeypatch):

    def fake_investigation_report(finding, retrieved_evidence):

        evidence_ids = [
            evidence["evidence_id"]
            for evidence in retrieved_evidence
        ]

        return InvestigationReport(
            summary=f"Investigation completed for {finding['finding_id']}.",
            established_facts=[
                "The supplied documents contain supporting evidence."
            ],
            unknowns=[
                "Further human verification may be required."
            ],
            assessment="supported_discrepancy",
            evidence_ids_used=evidence_ids,
            human_review_required=True,
            reviewer_guidance="Review the supporting documents.",
        )

    monkeypatch.setattr(
        investigation_graph,
        "generate_investigation_report",
        fake_investigation_report,
    )

    result = application_service.process_application("APP-001")

    assert result["application_id"] == "APP-001"
    assert result["processing_status"] == "completed"

    # APP-001 should generate two findings.
    assert len(result["findings"]) == 2

    # Both findings should receive individual investigations.
    assert len(result["investigation_results"]) == 2

    assert all(
        investigation["investigation_status"] == "completed"
        for investigation in result["investigation_results"]
    )

    # Every investigation must retrieve its own evidence.
    assert all(
        investigation["tool_calls"] > 0
        for investigation in result["investigation_results"]
    )

    assert all(
        investigation["failure_stage"] == "none"
        for investigation in result["investigation_results"]
    )

    # The two findings must remain distinguishable.
    finding_ids = {
        investigation["finding_id"]
        for investigation in result["investigation_results"]
    }

    assert finding_ids == {
        "APP-001-SALARY-001",
        "APP-001-CREDIT-001",
    }


def test_process_application_continues_after_investigation_failure(
    monkeypatch,
):

    call_count = {"value": 0}

    def fake_investigation_report(finding, retrieved_evidence):

        call_count["value"] += 1

        if call_count["value"] == 1:
            raise RuntimeError("Simulated Gemini failure.")

        evidence_ids = [
            evidence["evidence_id"]
            for evidence in retrieved_evidence
        ]

        return InvestigationReport(
            summary="Investigation completed.",
            established_facts=["Evidence was retrieved."],
            unknowns=["Some information remains unknown."],
            assessment="insufficient_evidence",
            evidence_ids_used=evidence_ids,
            human_review_required=True,
            reviewer_guidance="Continue human review.",
        )

    monkeypatch.setattr(
        investigation_graph,
        "generate_investigation_report",
        fake_investigation_report,
    )

    result = application_service.process_application("APP-001")

    assert result["processing_status"] == "completed_with_errors"
    assert len(result["investigation_results"]) == 2

    assert result["investigation_results"][0]["investigation_status"] == "failed"
    assert result["investigation_results"][1]["investigation_status"] == "completed"

    assert "Simulated Gemini failure." in (
        result["investigation_results"][0]["errors"]
    )

    # The first investigation failed during Gemini execution.
    assert (
        result["investigation_results"][0]["failure_stage"]
        == "gemini_investigation"
    )

    # The second investigation completed successfully.
    assert (
        result["investigation_results"][1]["failure_stage"]
        == "none"
    )