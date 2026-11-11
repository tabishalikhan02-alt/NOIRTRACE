
from uuid import uuid4

from app.models import ReviewAction, ReviewDecision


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
