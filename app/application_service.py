
from app.document_extractor import extract_application_fields
from app.verification_engine import verify_application_fields
from app.investigation_graph import build_investigation_graph

from app.investigation_repository import InvestigationRepository

from app.database import DATABASE_PATH
from app.finding_repository import FindingRepository


def process_application(application_id: str) -> dict:
    """
    Process a loan application through extraction,
    verification, and agentic investigation.
    """

    # 1. Extract application fields and evidence.
    extracted = extract_application_fields(application_id)

    # 2. Generate deterministic verification findings.
    findings = verify_application_fields(extracted)

    # 3. Persist verification findings.
    finding_repository = FindingRepository(str(DATABASE_PATH))
    finding_repository.save_findings(findings)
    investigation_repository = InvestigationRepository(str(DATABASE_PATH))
    
    # 3. Prepare the investigation graph.
    graph = build_investigation_graph()

    evidence_references = [
        evidence.model_dump(mode="json")
        for evidence in extracted["evidence_references"]
    ]

    investigation_results = []

    # 4. Investigate each finding requiring human review.
    for finding in findings:

        if not finding.requires_review:
            continue

        initial_state = {
            "failure_stage": "none",
            "application_id": application_id,
            "finding": finding.model_dump(mode="json"),
            "evidence_references": evidence_references,
            "retrieved_evidence": [],
            "established_facts": [],
            "unknowns": [],
            "investigation_report": {},
            "investigation_status": "pending",
            "tool_calls": 0,
            "errors": [],
        }

        try:
            result = graph.invoke(initial_state)

            investigation_result = {
                "finding_id": finding.finding_id,
                "application_id": application_id,
                "investigation_status": result["investigation_status"],
                "investigation_report": result["investigation_report"],
                "retrieved_evidence": result["retrieved_evidence"],
                "tool_calls": result["tool_calls"],
                "errors": result["errors"],
                "failure_stage": result["failure_stage"],
            }

        except Exception as error:
            investigation_result = {
                "finding_id": finding.finding_id,
                "application_id": application_id,
                "investigation_status": "failed",
                "investigation_report": None,
                "retrieved_evidence": [],
                "tool_calls": 0,
                "errors": [str(error)],
                "failure_stage": "graph_execution",
            }

        investigation_results.append(investigation_result)

        investigation_repository.save_result(investigation_result)

    # 5. Determine overall processing status.
    failed_investigations = [
        result
        for result in investigation_results
        if result["investigation_status"] != "completed"
    ]

    processing_status = (
        "completed_with_errors"
        if failed_investigations
        else "completed"
    )

    return {
        "application_id": application_id,
        "processing_status": processing_status,
        "findings": findings,
        "investigation_results": investigation_results,
        "evidence_references": evidence_references,
    }
