
from typing import Literal

from pydantic import BaseModel, Field
from datetime import datetime
from app.models import (
    EvidenceReference,
    VerificationFinding,
    ReviewAction,
    ReviewDecision,
    ReviewStatus,
)


from app.investigation_models import InvestigationReport


class InvestigationResultResponse(BaseModel):
    finding_id: str

    investigation_status: Literal[
        "pending",
        "in_progress",
        "completed",
        "failed",
    ]

    investigation_report: InvestigationReport | None = None

    retrieved_evidence: list[EvidenceReference]

    tool_calls: int

    errors: list[str]

    failure_stage: Literal[
        "none",
        "evidence_retrieval",
        "gemini_investigation",
        "report_validation",
        "graph_execution",
    ]


class ApplicationProcessingResponse(BaseModel):
    application_id: str

    processing_status: Literal[
        "completed",
        "completed_with_errors",
    ]

    findings: list[VerificationFinding]

    investigation_results: list[InvestigationResultResponse]

    evidence_references: list[EvidenceReference]


class FindingWithReviewStatus(VerificationFinding):
    review_status: ReviewStatus


class FindingsResponse(BaseModel):
    application_id: str
    findings: list[FindingWithReviewStatus]


class ReviewRequest(BaseModel):
    reviewer_id: str
    action: ReviewAction
    reasoning: str = Field(min_length=1)


class ReviewResponse(BaseModel):
    decision: ReviewDecision

class ReviewHistoryRecord(BaseModel):
    review_id: str
    application_id: str
    finding_id: str
    reviewer_id: str
    action: ReviewAction
    reasoning: str
    reviewed_at: datetime


class ReviewHistoryResponse(BaseModel):
    application_id: str
    reviews: list[ReviewHistoryRecord]

class InvestigationResultsResponse(BaseModel):
    application_id: str
    investigations: list[InvestigationResultResponse]