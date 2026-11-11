
import pytest

from app.models import (
    VerificationFinding,
    FindingSeverity,
)
from app.review_service import validate_finding_for_review


@pytest.fixture
def sample_finding():
    return VerificationFinding(
        finding_id="FIND-001",
        application_id="APP-001",
        finding_type="salary_mismatch",
        description="Declared salary differs from employer credits.",
        severity=FindingSeverity.MEDIUM,
        evidence_ids=["APP-001-E001", "APP-001-E002"],
        requires_review=True,
    )


def test_valid_finding_is_returned(sample_finding):

    result = validate_finding_for_review(
        application_id="APP-001",
        finding_id="FIND-001",
        findings=[sample_finding],
    )

    assert result == sample_finding


def test_nonexistent_finding_is_rejected():

    with pytest.raises(LookupError):

        validate_finding_for_review(
            application_id="APP-001",
            finding_id="FIND-999",
            findings=[],
        )


def test_finding_from_another_application_is_rejected(
    sample_finding,
):

    with pytest.raises(PermissionError):

        validate_finding_for_review(
            application_id="APP-002",
            finding_id="FIND-001",
            findings=[sample_finding],
        )


def test_duplicate_finding_ids_are_rejected(
    sample_finding,
):

    with pytest.raises(ValueError):

        validate_finding_for_review(
            application_id="APP-001",
            finding_id="FIND-001",
            findings=[sample_finding, sample_finding],
        )
