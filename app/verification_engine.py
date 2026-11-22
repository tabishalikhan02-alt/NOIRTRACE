
from app.models import (
    FindingSeverity,
    VerificationFinding,
)


def normalize_name(name: str) -> str:
    """Normalize names before comparing them."""

    return " ".join(name.casefold().split())


import re


def normalize_employer_name(name: str) -> str:
    """Normalize employer names for conservative comparison."""

    normalized = name.casefold().strip()

    # Remove punctuation and standardize whitespace.
    normalized = re.sub(r"[^\w\s]", " ", normalized)
    normalized = " ".join(normalized.split())

    # Remove recognized legal suffixes from the end.
    suffixes = [
        "private limited",
        "pvt ltd",
        "limited",
        "ltd",
    ]

    for suffix in suffixes:
        if normalized.endswith(" " + suffix):
            normalized = normalized[: -len(suffix)].strip()
            break

    return normalized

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
            and employer_name.strip()
            and transaction["description"]
            and transaction["description"].strip()
            and transaction["transaction_type"] == "credit"
            and normalize_employer_name(transaction["description"])
            == normalize_employer_name(employer_name)
        )
    ]

    employer_credits = [
        transaction["amount"]
        for transaction in employer_credit_transactions
    ]

    has_invalid_employer_credit_amount = any(
        not isinstance(amount, (int, float)) or isinstance(amount, bool)
        for amount in employer_credits
    )

    employer_credit_total = (
        sum(employer_credits)
        if not has_invalid_employer_credit_amount
        else None
    )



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

    if (
        declared_salary is None
        or not employer_credits
        or has_invalid_employer_credit_amount
    ):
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
                or not employer_name.strip()
                or not transaction["description"]
                or not transaction["description"].strip()
                or normalize_employer_name(transaction["description"])
                != normalize_employer_name(employer_name)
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
