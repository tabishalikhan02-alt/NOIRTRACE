
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class VerificationStatus(str, Enum):
    VERIFIED = "verified"
    NEEDS_REVIEW = "needs_review"
    UNABLE_TO_VERIFY = "unable_to_verify"


class VerificationResult(BaseModel):
    application_id: str

    status: VerificationStatus

    risk_indicators: list[str] = Field(default_factory=list)

    explanation: str


class DocumentType(str, Enum):
    IDENTITY = "identity"
    SALARY_SLIP = "salary_slip"
    BANK_STATEMENT = "bank_statement"


class Document(BaseModel):
    document_id: str
    application_id: str
    document_type: DocumentType
    file_name: str
    page_count: int = Field(gt=0)


class EvidenceReference(BaseModel):
    evidence_id: str
    document_id: str
    page_number: int = Field(gt=0)
    field_name: str
    extracted_value: str
    source_text: str


class ExtractedField(BaseModel):
    field_name: str
    value: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidence_id: str


class LoanApplication(BaseModel):
    application_id: str

    documents: list[Document] = Field(default_factory=list)

    evidence_references: list[EvidenceReference] = Field(
        default_factory=list
    )

    extracted_fields: list[ExtractedField] = Field(
        default_factory=list
    )

    verification_result: VerificationResult | None = None


class FindingSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class VerificationFinding(BaseModel):
    finding_id: str
    application_id: str
    finding_type: str
    description: str
    severity: FindingSeverity
    evidence_ids: list[str] = Field(default_factory=list)
    requires_review: bool = True


from datetime import datetime, timezone


class ReviewAction(str, Enum):
    ACCEPT_FINDING = "accept_finding"
    OVERRIDE_FINDING = "override_finding"
    REQUEST_INFORMATION = "request_information"

class ReviewStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    OVERRIDDEN = "overridden"
    INFORMATION_REQUESTED = "information_requested"


class ReviewDecision(BaseModel):
    review_id: str
    application_id: str
    finding_id: str
    reviewer_id: str
    action: ReviewAction
    reasoning: str = Field(min_length=1)
    reviewed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("reviewer_id", "reasoning")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty or whitespace.")

        return value


from app.models import VerificationFinding


def validate_finding_for_review(
    application_id: str,
    finding_id: str,
    findings: list[VerificationFinding],
) -> VerificationFinding:
    """Verify that a finding exists and belongs to the application."""

    matching_findings = [
        finding
        for finding in findings
        if finding.finding_id == finding_id
    ]

    if not matching_findings:
        raise LookupError(
            f"Finding '{finding_id}' does not exist."
        )

    if len(matching_findings) > 1:
        raise ValueError(
            f"Duplicate finding ID '{finding_id}' detected."
        )

    finding = matching_findings[0]

    if finding.application_id != application_id:
        raise PermissionError(
            "The finding does not belong to this application."
        )

    return finding

