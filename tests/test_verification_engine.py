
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

def test_unattributed_credit_references_correct_evidence():
    fields = extract_application_fields("APP-001")

    findings = verify_application_fields(fields)

    upi_finding = next(
        finding
        for finding in findings
        if finding.finding_type == "unattributed_credit"
    )

    evidence_by_id = {
        evidence.evidence_id: evidence
        for evidence in fields["evidence_references"]
    }

    assert upi_finding.evidence_ids == ["APP-001-E006"]

    evidence = evidence_by_id["APP-001-E006"]

    assert evidence.document_id == "DOC-003"
    assert evidence.field_name == "credit_transaction"
    assert evidence.extracted_value == "10000"
    assert "UPI Transfer - R. Mehta" in evidence.source_text
    assert "₹10,000" in evidence.source_text

def test_identity_mismatch_references_correct_evidence():
    fields = extract_application_fields("APP-001")

    # Simulate an extracted name that differs from the identity document.
    fields["salary"]["employee_name"] = "Ananya K Sharma"

    findings = verify_application_fields(fields)

    name_finding = next(
        finding
        for finding in findings
        if finding.finding_type == "identity_name_mismatch"
    )

    evidence_by_id = {
        evidence.evidence_id: evidence
        for evidence in fields["evidence_references"]
    }

    assert name_finding.evidence_ids == [
        "APP-001-E003",
        "APP-001-E004",
        "APP-001-E005",
    ]

    assert evidence_by_id["APP-001-E003"].document_id == "DOC-001"
    assert evidence_by_id["APP-001-E004"].document_id == "DOC-002"
    assert evidence_by_id["APP-001-E005"].document_id == "DOC-003"


def test_normalize_employer_name():
    from app.verification_engine import normalize_employer_name

    assert normalize_employer_name("ABC Technologies") == "abc technologies"

    assert (
        normalize_employer_name("ABC Technologies Pvt Ltd")
        == "abc technologies"
    )

    assert (
        normalize_employer_name("ABC Technologies Private Limited")
        == "abc technologies"
    )

    assert (
        normalize_employer_name("ABC-Technologies")
        == "abc technologies"
    )


def test_normalize_employer_name_does_not_remove_internal_words():
    from app.verification_engine import normalize_employer_name

    assert (
        normalize_employer_name("ABC Technology Services")
        == "abc technology services"
    )


def test_employer_credit_matches_after_suffix_normalization():
    from app.verification_engine import verify_application_fields

    fields = {
        "application_id": "TEST-EMP-001",
        "identity": {
            "full_name": "Rahul Sharma",
        },
        "salary": {
            "employee_name": "Rahul Sharma",
            "employer_name": "ABC Technologies Private Limited",
            "net_monthly_salary": 45000,
        },
        "bank_statement": {
            "account_holder": "Rahul Sharma",
            "transactions": [
                {
                    "transaction_type": "credit",
                    "description": "ABC Technologies",
                    "amount": 45000,
                }
            ],
        },
    }

    findings = verify_application_fields(fields)

    finding_types = [finding.finding_type for finding in findings]

    assert "salary_unable_to_verify" not in finding_types
    assert "salary_credit_mismatch" not in finding_types
    assert "unattributed_credit" not in finding_types


def test_blank_employer_name_does_not_match_blank_transaction_description():
    from app.verification_engine import verify_application_fields

    fields = {
        "application_id": "TEST-EMP-002",
        "identity": {
            "full_name": "Rahul Sharma",
        },
        "salary": {
            "employee_name": "Rahul Sharma",
            "employer_name": "",
            "net_monthly_salary": 45000,
        },
        "bank_statement": {
            "account_holder": "Rahul Sharma",
            "transactions": [
                {
                    "transaction_type": "credit",
                    "description": "",
                    "amount": 45000,
                }
            ],
        },
    }

    findings = verify_application_fields(fields)

    finding_types = [finding.finding_type for finding in findings]

    assert "salary_unable_to_verify" in finding_types
    assert "unattributed_credit" in finding_types


def test_missing_transaction_description_does_not_match_employer():
    from app.verification_engine import verify_application_fields

    fields = {
        "application_id": "TEST-EMP-003",
        "identity": {
            "full_name": "Rahul Sharma",
        },
        "salary": {
            "employee_name": "Rahul Sharma",
            "employer_name": "ABC Technologies",
            "net_monthly_salary": 45000,
        },
        "bank_statement": {
            "account_holder": "Rahul Sharma",
            "transactions": [
                {
                    "transaction_type": "credit",
                    "description": "",
                    "amount": 45000,
                }
            ],
        },
    }

    findings = verify_application_fields(fields)

    finding_types = [finding.finding_type for finding in findings]

    assert "salary_unable_to_verify" in finding_types
    assert "unattributed_credit" in finding_types


def test_salary_mismatch_handles_missing_transaction_evidence_id():
    fields = {
        "application_id": "TEST-EVIDENCE-001",
        "identity": {
            "full_name": "Rahul Sharma",
        },
        "salary": {
            "employee_name": "Rahul Sharma",
            "employer_name": "ABC Technologies",
            "net_monthly_salary": 45000,
            "net_monthly_salary_evidence_id": "E001",
        },
        "bank_statement": {
            "account_holder": "Rahul Sharma",
            "transactions": [
                {
                    "transaction_type": "credit",
                    "description": "ABC Technologies",
                    "amount": 35000,
                    # Intentionally missing evidence_id.
                }
            ],
        },
    }

    findings = verify_application_fields(fields)

    salary_finding = next(
        finding
        for finding in findings
        if finding.finding_type == "salary_credit_mismatch"
    )

    assert salary_finding.evidence_ids == ["E001"]


def test_missing_declared_salary_returns_unable_to_verify():
    fields = {
        "application_id": "TEST-EVIDENCE-002",
        "identity": {
            "full_name": "Rahul Sharma",
        },
        "salary": {
            "employee_name": "Rahul Sharma",
            "employer_name": "ABC Technologies",
            "net_monthly_salary": None,
            "net_monthly_salary_evidence_id": "E001",
        },
        "bank_statement": {
            "account_holder": "Rahul Sharma",
            "transactions": [
                {
                    "transaction_type": "credit",
                    "description": "ABC Technologies",
                    "amount": 35000,
                    "evidence_id": "E002",
                }
            ],
        },
    }

    findings = verify_application_fields(fields)

    finding_types = [
        finding.finding_type for finding in findings
    ]

    assert "salary_unable_to_verify" in finding_types
    assert "salary_credit_mismatch" not in finding_types

    salary_finding = next(
        finding for finding in findings
        if finding.finding_type == "salary_unable_to_verify"
    )

    assert salary_finding.evidence_ids == ["E001", "E002"]


def test_missing_employer_name_does_not_assume_salary_source():
    fields = {
        "application_id": "TEST-EVIDENCE-003",
        "identity": {
            "full_name": "Rahul Sharma",
        },
        "salary": {
            "employee_name": "Rahul Sharma",
            "employer_name": None,
            "net_monthly_salary": 45000,
        },
        "bank_statement": {
            "account_holder": "Rahul Sharma",
            "transactions": [
                {
                    "transaction_type": "credit",
                    "description": "ABC Technologies",
                    "amount": 45000,
                    "evidence_id": "E001",
                }
            ],
        },
    }

    findings = verify_application_fields(fields)

    finding_types = [
        finding.finding_type for finding in findings
    ]

    assert "salary_unable_to_verify" in finding_types
    assert "unattributed_credit" in finding_types
    assert "salary_credit_mismatch" not in finding_types


def test_empty_bank_transactions_return_unable_to_verify():
    fields = {
        "application_id": "TEST-EVIDENCE-004",
        "identity": {
            "full_name": "Rahul Sharma",
        },
        "salary": {
            "employee_name": "Rahul Sharma",
            "employer_name": "ABC Technologies",
            "net_monthly_salary": 45000,
        },
        "bank_statement": {
            "account_holder": "Rahul Sharma",
            "transactions": [],
        },
    }

    findings = verify_application_fields(fields)

    finding_types = [
        finding.finding_type for finding in findings
    ]

    assert "salary_unable_to_verify" in finding_types
    assert "salary_credit_mismatch" not in finding_types
    assert "unattributed_credit" not in finding_types


def test_missing_transaction_amount_does_not_crash():
    fields = {
        "application_id": "TEST-EVIDENCE-005",
        "identity": {
            "full_name": "Rahul Sharma",
        },
        "salary": {
            "employee_name": "Rahul Sharma",
            "employer_name": "ABC Technologies",
            "net_monthly_salary": 45000,
        },
        "bank_statement": {
            "account_holder": "Rahul Sharma",
            "transactions": [
                {
                    "transaction_type": "credit",
                    "description": "ABC Technologies",
                    "amount": None,
                    "evidence_id": "E001",
                }
            ],
        },
    }

    findings = verify_application_fields(fields)

    finding_types = [
        finding.finding_type for finding in findings
    ]

    assert "salary_unable_to_verify" in finding_types
    assert "salary_credit_mismatch" not in finding_types

def test_non_numeric_transaction_amount_does_not_crash():
    fields = {
        "application_id": "TEST-EVIDENCE-006",
        "identity": {
            "full_name": "Rahul Sharma",
        },
        "salary": {
            "employee_name": "Rahul Sharma",
            "employer_name": "ABC Technologies",
            "net_monthly_salary": 45000,
        },
        "bank_statement": {
            "account_holder": "Rahul Sharma",
            "transactions": [
                {
                    "transaction_type": "credit",
                    "description": "ABC Technologies",
                    "amount": "unknown",
                    "evidence_id": "E001",
                }
            ],
        },
    }

    findings = verify_application_fields(fields)

    finding_types = [
        finding.finding_type for finding in findings
    ]

    assert "salary_unable_to_verify" in finding_types
    assert "salary_credit_mismatch" not in finding_types