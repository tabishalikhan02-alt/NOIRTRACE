
from uuid import uuid4

from app.models import ReviewAction, ReviewDecision, VerificationFinding
from app.review_repository import ReviewRepository


def create_review_decision(
    application_id: str,
    finding_id: str,
    reviewer_id: str,
    action: ReviewAction,
    reasoning: str,
) -> ReviewDecision:
    """Create a validated human review decision."""

    decision = ReviewDecision(
        review_id=f"REV-{uuid4().hex[:8].upper()}",
        application_id=application_id,
        finding_id=finding_id,
        reviewer_id=reviewer_id,
        action=action,
        reasoning=reasoning,
    )

    return decision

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


def record_review_decision(
    repository: ReviewRepository,
    application_id: str,
    finding_id: str,
    reviewer_id: str,
    action: ReviewAction,
    reasoning: str,
    findings: list[VerificationFinding],
) -> ReviewDecision:
    """Validate, create, and persist a human review decision."""

    validate_finding_for_review(
        application_id=application_id,
        finding_id=finding_id,
        findings=findings,
    )

    decision = create_review_decision(
        application_id=application_id,
        finding_id=finding_id,
        reviewer_id=reviewer_id,
        action=action,
        reasoning=reasoning,
    )

    repository.save_review_decision(decision)

    return decision
