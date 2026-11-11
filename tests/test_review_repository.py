
from app.models import ReviewAction
from app.review_service import create_review_decision
from app.review_repository import ReviewRepository


def test_save_and_retrieve_review_decision(tmp_path):

    db_path = tmp_path / "test_reviews.db"

    repository = ReviewRepository(str(db_path))

    decision = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.ACCEPT_FINDING,
        reasoning="Evidence supports the finding.",
    )

    repository.save_review_decision(decision)

    history = repository.get_review_history("APP-001")

    assert len(history) == 1
    assert history[0].review_id == decision.review_id
    assert history[0].action == ReviewAction.ACCEPT_FINDING


def test_multiple_reviews_are_preserved(tmp_path):

    db_path = tmp_path / "test_reviews.db"

    repository = ReviewRepository(str(db_path))

    first_decision = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.ACCEPT_FINDING,
        reasoning="Initial review supports the finding.",
    )

    second_decision = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-002",
        action=ReviewAction.OVERRIDE_FINDING,
        reasoning="Additional evidence changes the assessment.",
    )

    repository.save_review_decision(first_decision)
    repository.save_review_decision(second_decision)

    history = repository.get_review_history("APP-001")

    assert len(history) == 2

    assert history[0].review_id == first_decision.review_id
    assert history[1].review_id == second_decision.review_id


def test_filter_review_history_by_finding(tmp_path):

    db_path = tmp_path / "test_reviews.db"

    repository = ReviewRepository(str(db_path))

    first_decision = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.ACCEPT_FINDING,
        reasoning="First finding reviewed.",
    )

    second_decision = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-002",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.REQUEST_INFORMATION,
        reasoning="More information is required.",
    )

    repository.save_review_decision(first_decision)
    repository.save_review_decision(second_decision)

    history = repository.get_review_history(
        application_id="APP-001",
        finding_id="FIND-002",
    )

    assert len(history) == 1
    assert history[0].finding_id == "FIND-002"


def test_review_history_is_isolated_by_application(tmp_path):

    db_path = tmp_path / "test_reviews.db"

    repository = ReviewRepository(str(db_path))

    decision = create_review_decision(
        application_id="APP-001",
        finding_id="FIND-001",
        reviewer_id="REVIEWER-001",
        action=ReviewAction.ACCEPT_FINDING,
        reasoning="Reviewed successfully.",
    )

    repository.save_review_decision(decision)

    history = repository.get_review_history("APP-002")

    assert history == []
