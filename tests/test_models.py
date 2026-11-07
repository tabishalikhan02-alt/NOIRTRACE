
import pytest
from pydantic import ValidationError

from app.models import (
    VerificationStatus,
    VerificationResult,
    DocumentType,
    Document,
    EvidenceReference,
    ExtractedField,
    LoanApplication,
    FindingSeverity,
    VerificationFinding,
    ReviewAction,
    ReviewDecision,
)


def test_valid_verification_result():
    result = VerificationResult(
        application_id="APP-001",
        status=VerificationStatus.NEEDS_REVIEW,
        risk_indicators=["unexplained_credit"],
        explanation="Additional credit requires investigation",
    )

    assert result.status == VerificationStatus.NEEDS_REVIEW


def test_invalid_verification_status():
    with pytest.raises(ValidationError):
        VerificationResult(
            application_id="APP-001",
            status="maybe_verified",
            explanation="Test",
        )


def test_document_rejects_invalid_page_count():
    with pytest.raises(ValidationError):
        Document(
            document_id="DOC-001",
            application_id="APP-001",
            document_type=DocumentType.SALARY_SLIP,
            file_name="salary.pdf",
            page_count=0,
        )


def test_extracted_field_rejects_invalid_confidence():
    with pytest.raises(ValidationError):
        ExtractedField(
            field_name="monthly_salary",
            value="45000",
            confidence=1.5,
            evidence_id="EV-001",
        )


def test_loan_application_accepts_nested_models():
    doc = Document(
        document_id="DOC-001",
        application_id="APP-001",
        document_type=DocumentType.SALARY_SLIP,
        file_name="salary.pdf",
        page_count=2,
    )

    app = LoanApplication(
        application_id="APP-001",
        documents=[doc],
    )

    assert len(app.documents) == 1
    assert app.documents[0].document_id == "DOC-001"


def test_review_decision_generates_timestamp():
    review = ReviewDecision(
        review_id="REV-001",
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.REQUEST_INFORMATION,
        reasoning="Clarification required",
    )

    assert review.reviewed_at is not None
