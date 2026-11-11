
from typing import TypedDict, Literal, Any


class InvestigationState(TypedDict):
    # Application being investigated
    application_id: str

    # Verification finding that triggered the investigation
    finding: dict[str, Any]

    # Evidence references associated with the application
    evidence_references: list[dict[str, Any]]

    # Evidence retrieved during the investigation
    retrieved_evidence: list[dict[str, Any]]

    # Conclusions supported by retrieved evidence
    established_facts: list[str]

    # Information that cannot currently be verified
    unknowns: list[str]
    investigation_report: dict[str, Any]

    # Overall investigation status
    investigation_status: Literal[
        "pending",
        "in_progress",
        "completed",
        "failed"
    ]

    # Number of tool calls made during investigation
    tool_calls: int

    # Errors encountered during investigation
    errors: list[str]
