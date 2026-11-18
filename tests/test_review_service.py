
import pytest

from pydantic import ValidationError

from app.models import ReviewAction, ReviewStatus
from app.models import VerificationFinding, FindingSeverity
from app.review_service import (
    create_review_decision,
    get_finding_review_status,
    record_review_decision,
)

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

from app.review_repository import ReviewRepository
from app.review_service import record_review_decision

def test_record_review_decision_persists_to_database(tmp_path):

    repository = ReviewRepository(
        str(tmp_path / "reviews.db")
    )

    finding = VerificationFinding(
        finding_id="FIND-001",
        application_id="APP-001",
        finding_type="salary_mismatch",
        description="Declared salary differs from employer credits.",
        severity=FindingSeverity.MEDIUM,
        evidence_ids=["APP-001-E001", "APP-001-E002"],
        requires_review=True,
    )

    decision = record_review_decision(
        repository=repository,
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.ACCEPT_FINDING,
        reasoning="The retrieved evidence supports this finding.",
        findings=[finding],
    )

    history = repository.get_review_history("APP-001")

    assert len(history) == 1
    assert history[0].review_id == decision.review_id
    assert history[0].action == ReviewAction.ACCEPT_FINDING


def test_invalid_review_is_not_saved_to_database(tmp_path):

    repository = ReviewRepository(
        str(tmp_path / "reviews.db")
    )

    finding = VerificationFinding(
        finding_id="FIND-001",
        application_id="APP-001",
        finding_type="salary_mismatch",
        description="Salary discrepancy detected.",
        severity=FindingSeverity.MEDIUM,
        evidence_ids=["APP-001-E001"],
        requires_review=True,
    )

    with pytest.raises(PermissionError):
        record_review_decision(
            repository=repository,
            application_id="APP-002",
            finding_id="FIND-001",
            reviewer_id="REVIEWER-001",
            action=ReviewAction.ACCEPT_FINDING,
            reasoning="Attempted review against another application.",
            findings=[finding],
        )

    history = repository.get_review_history("APP-002")

    assert history == []
def test_finding_without_review_has_pending_status(tmp_path):

    repository = ReviewRepository(
        str(tmp_path / "reviews.db")
    )

    status = get_finding_review_status(
        repository=repository,
        application_id="APP-001",
        finding_id="FIND-001",
    )

    assert status == ReviewStatus.PENDING


@pytest.mark.parametrize(
    "action, expected_status",
    [
        (
            ReviewAction.ACCEPT_FINDING,
            ReviewStatus.ACCEPTED,
        ),
        (
            ReviewAction.OVERRIDE_FINDING,
            ReviewStatus.OVERRIDDEN,
        ),
        (
            ReviewAction.REQUEST_INFORMATION,
            ReviewStatus.INFORMATION_REQUESTED,
        ),
    ],
)
def test_finding_review_status_matches_latest_action(
    tmp_path,
    action,
    expected_status,
):

    repository = ReviewRepository(
        str(tmp_path / "reviews.db")
    )

    decision = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=action,
        reasoning="Reviewed the supporting evidence.",
    )

    repository.save_review_decision(decision)

    status = get_finding_review_status(
        repository=repository,
        application_id="APP-001",
        finding_id="FIND-001",
    )

    assert status == expected_status

def test_latest_review_determines_current_status(tmp_path):

    repository = ReviewRepository(
        str(tmp_path / "reviews.db")
    )

    actions = [
        ReviewAction.REQUEST_INFORMATION,
        ReviewAction.OVERRIDE_FINDING,
        ReviewAction.ACCEPT_FINDING,
    ]

    for action in actions:
        decision = create_review_decision(
            application_id="APP-001",
            finding_id="FIND-001",
            reviewer_id="REVIEWER-001",
            action=action,
            reasoning="Review decision recorded for testing.",
        )
        repository.save_review_decision(decision)

    status = get_finding_review_status(
        repository=repository,
        application_id="APP-001",
        finding_id="FIND-001",
    )

    history = repository.get_review_history(
        "APP-001",
        "FIND-001",
    )

    assert status == ReviewStatus.ACCEPTED
    assert len(history) == 3
    assert history[-1].action == ReviewAction.ACCEPT_FINDING