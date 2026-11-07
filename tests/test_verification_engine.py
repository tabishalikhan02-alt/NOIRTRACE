
from app.document_extractor import extract_application_fields
from app.verification_engine import verify_application_fields


def test_verify_application_fields():
    fields = extract_application_fields("APP-001")

    findings = verify_application_fields(fields)

    assert len(findings) == 2

    finding_types = {
        finding.finding_type for finding in findings
    }

    assert "salary_credit_mismatch" in finding_types
    assert "unattributed_credit" in finding_types


def test_detect_salary_credit_mismatch():
    fields = extract_application_fields("APP-001")

    findings = verify_application_fields(fields)

    salary_finding = next(
        finding for finding in findings
        if finding.finding_type == "salary_credit_mismatch"
    )

    assert "45000" in salary_finding.description
    assert "35000" in salary_finding.description


def test_detect_unattributed_credit():
    fields = extract_application_fields("APP-001")

    findings = verify_application_fields(fields)

    credit_finding = next(
        finding for finding in findings
        if finding.finding_type == "unattributed_credit"
    )

    assert "10000" in credit_finding.description
    assert "R. Mehta" in credit_finding.description


def test_normalize_name():
    from app.verification_engine import normalize_name

    assert normalize_name("Ananya Sharma") == "ananya sharma"
    assert normalize_name("  ANANYA   SHARMA ") == "ananya sharma"
