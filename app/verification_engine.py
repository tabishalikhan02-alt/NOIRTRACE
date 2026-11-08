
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

    identity_name = fields["identity"]["full_name"]
    salary_name = fields["salary"]["employee_name"]
    bank_name = fields["bank_statement"]["account_holder"]

    # Check 1: Compare applicant names across documents.
    names = [identity_name, salary_name, bank_name]

    if not all(names):
        findings.append(
            VerificationFinding(
                finding_id=f"{application_id}-NAME-001",
                application_id=application_id,
                finding_type="missing_identity_information",
                description="One or more documents are missing the applicant's name.",
                severity=FindingSeverity.MEDIUM,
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
            )
        )

    # Check 2: Compare declared salary against employer credits.
    declared_salary = fields["salary"]["net_monthly_salary"]
    employer_name = fields["salary"]["employer_name"]

    transactions = fields["bank_statement"]["transactions"]

    employer_credit_transactions = [
    transaction
    for transaction in transactions
    if (
        transaction["transaction_type"] == "credit"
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
    salary_evidence_id = fields["salary"].get(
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
            and transaction["description"].strip().casefold()
            != employer_name.strip().casefold()
        )
    ]

    for index, transaction in enumerate(other_credits, start=1):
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
            )
        )

    return findings
