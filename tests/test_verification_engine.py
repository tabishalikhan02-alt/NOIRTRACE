
from app.document_extractor import extract_application_fields
from app.verification_engine import verify_application_fields
from app.document_extractor import extract_application_fields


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

def test_salary_finding_references_correct_evidence():
    # Run the complete extraction and verification workflow.
    fields = extract_application_fields("APP-001")
    findings = verify_application_fields(fields)

    # Find the salary mismatch.
    salary_finding = next(
        finding
        for finding in findings
        if finding.finding_type == "salary_credit_mismatch"
    )

    # Create an evidence lookup using evidence IDs.
    evidence_by_id = {
        evidence.evidence_id: evidence
        for evidence in fields["evidence_references"]
    }

    # Verify both evidence references are attached.
    assert salary_finding.evidence_ids == [
        "APP-001-E001",
        "APP-001-E002",
    ]

    # Verify salary slip evidence.
    salary_evidence = evidence_by_id["APP-001-E001"]

    assert salary_evidence.document_id == "DOC-002"
    assert salary_evidence.extracted_value == "45000"
    assert "Net Monthly Salary" in salary_evidence.source_text
    assert "₹45,000" in salary_evidence.source_text

    # Verify bank statement evidence.
    bank_evidence = evidence_by_id["APP-001-E002"]

    assert bank_evidence.document_id == "DOC-003"
    assert bank_evidence.extracted_value == "35000"
    assert "Northstar Technologies" in bank_evidence.source_text
    assert "₹35,000" in bank_evidence.source_text
