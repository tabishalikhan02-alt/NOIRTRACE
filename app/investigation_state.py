

from typing import TypedDict, Literal, Any


class InvestigationState(TypedDict):
    application_id: str

    finding: dict[str, Any]

    evidence_references: list[dict[str, Any]]
    retrieved_evidence: list[dict[str, Any]]

    established_facts: list[str]
    unknowns: list[str]

    investigation_report: dict[str, Any]

    investigation_status: Literal[
        "pending",
        "in_progress",
        "completed",
        "failed",
    ]

    failure_stage: Literal[
        "none",
        "evidence_retrieval",
        "gemini_investigation",
        "report_validation",
        "graph_execution",
    ]

    tool_calls: int
    errors: list[str]
