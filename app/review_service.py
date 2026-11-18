
from uuid import uuid4

from app.models import ReviewAction, ReviewDecision, VerificationFinding, ReviewStatus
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

def get_review_status(action: ReviewAction) -> ReviewStatus:
    status_mapping = {
        ReviewAction.ACCEPT_FINDING: ReviewStatus.ACCEPTED,
        ReviewAction.OVERRIDE_FINDING: ReviewStatus.OVERRIDDEN,
        ReviewAction.REQUEST_INFORMATION: ReviewStatus.INFORMATION_REQUESTED,
    }

    return status_mapping[action]

def get_finding_review_status(
    repository: ReviewRepository,
    application_id: str,
    finding_id: str,
) -> ReviewStatus:
    latest_review = repository.get_latest_review(
        application_id=application_id,
        finding_id=finding_id,
    )

    if latest_review is None:
        return ReviewStatus.PENDING

    return get_review_status(latest_review.action)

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
