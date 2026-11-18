
import pytest

from app.finding_repository import FindingRepository
from app.models import FindingSeverity, VerificationFinding


@pytest.fixture
def repository(tmp_path):
    db_path = tmp_path / "test_noirtrace.db"
    return FindingRepository(str(db_path))


def test_save_and_retrieve_findings(repository):
    findings = [
        VerificationFinding(
            finding_id="APP-TEST-001-SALARY-001",
            application_id="APP-TEST-001",
            finding_type="salary_credit_mismatch",
            description="Declared salary differs from employer credits.",
            severity=FindingSeverity.MEDIUM,
            evidence_ids=["E001", "E002"],
            requires_review=True,
        )
    ]

    repository.save_findings(findings)

    retrieved = repository.get_findings("APP-TEST-001")

    assert len(retrieved) == 1
    assert retrieved[0].finding_id == "APP-TEST-001-SALARY-001"
    assert retrieved[0].severity == FindingSeverity.MEDIUM
    assert retrieved[0].evidence_ids == ["E001", "E002"]
    assert retrieved[0].requires_review is True


def test_retrieve_findings_for_unknown_application(repository):
    retrieved = repository.get_findings("APP-UNKNOWN")

    assert retrieved == []


def test_findings_are_isolated_by_application(repository):
    findings = [
        VerificationFinding(
            finding_id="APP-001-F001",
            application_id="APP-001",
            finding_type="unattributed_credit",
            description="Unattributed credit detected.",
            severity=FindingSeverity.LOW,
            evidence_ids=["E006"],
        ),
        VerificationFinding(
            finding_id="APP-002-F001",
            application_id="APP-002",
            finding_type="identity_name_mismatch",
            description="Identity names do not match.",
            severity=FindingSeverity.MEDIUM,
            evidence_ids=["E003", "E004"],
        ),
    ]

    repository.save_findings(findings)

    retrieved = repository.get_findings("APP-001")

    assert len(retrieved) == 1
    assert retrieved[0].application_id == "APP-001"


def test_saving_same_finding_twice_updates_existing_record(repository):
    original = VerificationFinding(
        finding_id="APP-TEST-001-F001",
        application_id="APP-TEST-001",
        finding_type="salary_credit_mismatch",
        description="Original description.",
        severity=FindingSeverity.MEDIUM,
        evidence_ids=["E001"],
    )

    updated = VerificationFinding(
        finding_id="APP-TEST-001-F001",
        application_id="APP-TEST-001",
        finding_type="salary_credit_mismatch",
        description="Updated description.",
        severity=FindingSeverity.HIGH,
        evidence_ids=["E001", "E002"],
    )

    repository.save_findings([original])
    repository.save_findings([updated])

    retrieved = repository.get_findings("APP-TEST-001")

    assert len(retrieved) == 1
    assert retrieved[0].description == "Updated description."
    assert retrieved[0].severity == FindingSeverity.HIGH
    assert retrieved[0].evidence_ids == ["E001", "E002"]
