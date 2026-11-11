
import pytest

from pydantic import ValidationError

from app.models import ReviewAction
from app.review_service import create_review_decision


@pytest.mark.parametrize(
    "action",
    [
        ReviewAction.ACCEPT_FINDING,
        ReviewAction.OVERRIDE_FINDING,
        ReviewAction.REQUEST_INFORMATION,
    ],
)
def test_create_review_decision_for_all_actions(action):

    decision = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=action,
        reasoning="Reviewed the supporting financial evidence.",
    )

    assert decision.application_id == "APP-001"
    assert decision.finding_id == "FIND-001"
    assert decision.reviewer_id == "REVIEWER-001"
    assert decision.action == action
    assert decision.reasoning == (
        "Reviewed the supporting financial evidence."
    )


def test_review_decision_generates_unique_ids():

    decision_one = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.ACCEPT_FINDING,
        reasoning="Evidence supports the finding.",
    )

    decision_two = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.ACCEPT_FINDING,
        reasoning="Evidence supports the finding.",
    )

    assert decision_one.review_id != decision_two.review_id


def test_review_decision_generates_timestamp():

    decision = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.ACCEPT_FINDING,
        reasoning="Evidence supports the finding.",
    )

    assert decision.reviewed_at is not None
    assert decision.reviewed_at.tzinfo is not None


def test_review_decision_rejects_empty_reasoning():

    with pytest.raises(ValidationError):
        create_review_decision(
            application_id="APP-001",
            finding_id="FIND-001",
            reviewer_id="REVIEWER-001",
            action=ReviewAction.ACCEPT_FINDING,
            reasoning="",
        )
