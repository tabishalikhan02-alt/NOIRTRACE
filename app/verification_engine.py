
from app.document_extractor import extract_application_fields
from app.models import (
    FindingSeverity,
    VerificationFinding,
)


def normalize_name(name: str) -> str:
    """Normalize names before comparing them."""

    return " ".join(name.casefold().split())


def verify_application_fields(fields: dict) -> list[VerificationFinding]:
    """Identify inconsistencies across extracted application fields."""

    findings = []

    application_id = fields["application_id"]

    identity = fields["identity"]
    salary = fields["salary"]
    bank_statement = fields["bank_statement"]

    identity_name = identity["full_name"]
    salary_name = salary["employee_name"]
    bank_name = bank_statement["account_holder"]

    # Check 1: Compare applicant names across documents.
    names = [identity_name, salary_name, bank_name]

    name_evidence_ids = [
        evidence_id
        for evidence_id in [
            identity.get("full_name_evidence_id"),
            salary.get("employee_name_evidence_id"),
            bank_statement.get("account_holder_evidence_id"),
        ]
        if evidence_id
    ]

    if not all(names):
        findings.append(
            VerificationFinding(
                finding_id=f"{application_id}-NAME-001",
                application_id=application_id,
                finding_type="missing_identity_information",
                description=(
                    "One or more documents are missing the applicant's name."
                ),
                severity=FindingSeverity.MEDIUM,
                evidence_ids=name_evidence_ids,
            )
        )

    elif not (
        normalize_name(identity_name)
        == normalize_name(salary_name)
        == normalize_name(bank_name)
    ):
        findings.append(
            VerificationFinding(
                finding_id=f"{application_id}-NAME-001",
                application_id=application_id,
                finding_type="identity_name_mismatch",
                description=(
                    "The applicant's name is inconsistent across "
                    "the identity, salary, and bank documents."
                ),
                severity=FindingSeverity.MEDIUM,
                evidence_ids=name_evidence_ids,
            )
        )

    # Check 2: Compare declared salary against employer credits.
    declared_salary = salary["net_monthly_salary"]
    employer_name = salary["employer_name"]

    transactions = bank_statement["transactions"]

    employer_credit_transactions = [
        transaction
        for transaction in transactions
        if (
            employer_name
            and transaction["transaction_type"] == "credit"
            and transaction["description"].strip().casefold()
            == employer_name.strip().casefold()
        )
    ]

    employer_credits = [
        transaction["amount"]
        for transaction in employer_credit_transactions
    ]

    employer_credit_total = sum(employer_credits)

    # Collect evidence supporting the salary comparison.
    salary_evidence_id = salary.get(
        "net_monthly_salary_evidence_id"
    )

    employer_credit_evidence_ids = [
        transaction["evidence_id"]
        for transaction in employer_credit_transactions
        if transaction.get("evidence_id")
    ]

    salary_evidence_ids = [
        evidence_id
        for evidence_id in [
            salary_evidence_id,
            *employer_credit_evidence_ids,
        ]
        if evidence_id
    ]

    if declared_salary is None or not employer_credits:
        findings.append(
            VerificationFinding(
                finding_id=f"{application_id}-SALARY-001",
                application_id=application_id,
                finding_type="salary_unable_to_verify",
                description=(
                    "The declared salary could not be compared "
                    "with an identified employer credit."
                ),
                severity=FindingSeverity.MEDIUM,
                evidence_ids=salary_evidence_ids,
            )
        )

    elif employer_credit_total != declared_salary:
        findings.append(
            VerificationFinding(
                finding_id=f"{application_id}-SALARY-001",
                application_id=application_id,
                finding_type="salary_credit_mismatch",
                description=(
                    f"The salary slip declares ₹{declared_salary}, "
                    f"but identified employer credits total "
                    f"₹{employer_credit_total}."
                ),
                severity=FindingSeverity.MEDIUM,
                evidence_ids=salary_evidence_ids,
            )
        )

    # Check 3: Identify credits that do not match the stated employer.
    other_credits = [
        transaction
        for transaction in transactions
        if (
            transaction["transaction_type"] == "credit"
            and (
                not employer_name
                or transaction["description"].strip().casefold()
                != employer_name.strip().casefold()
            )
        )
    ]

    for index, transaction in enumerate(other_credits, start=1):

        transaction_evidence_ids = (
            [transaction["evidence_id"]]
            if transaction.get("evidence_id")
            else []
        )

        findings.append(
            VerificationFinding(
                finding_id=f"{application_id}-CREDIT-{index:03d}",
                application_id=application_id,
                finding_type="unattributed_credit",
                description=(
                    f"A credit of ₹{transaction['amount']} from "
                    f"'{transaction['description']}' was identified. "
                    "Its source and relationship to salary "
                    "have not been established."
                ),
                severity=FindingSeverity.LOW,
                evidence_ids=transaction_evidence_ids,
            )
        )

    return findings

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
