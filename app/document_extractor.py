
import re


def extract_labeled_value(content: str, label: str) -> str | None:
    """Extract a value written as a bold Markdown label."""

    pattern = (
        rf"^\s*\*\*{re.escape(label)}:\*\*\s*(.+?)\s*$"
    )

    match = re.search(pattern, content, re.MULTILINE)

    return match.group(1).strip() if match else None


def extract_table_value(content: str, label: str) -> str | None:
    """Extract a value from a two-column Markdown table."""

    for line in content.splitlines():
        if "|" not in line:
            continue

        cells = [
            cell.strip().replace("**", "")
            for cell in line.strip().strip("|").split("|")
        ]

        if len(cells) != 2:
            continue

        if cells[0].strip().lower() == label.lower():
            return cells[1].strip()

    return None

def extract_labeled_source_line(
    content: str,
    label: str,
) -> str | None:
    """Return the original line containing a labeled value."""

    pattern = rf"^\s*\*\*{re.escape(label)}:\*\*\s*.+$"

    match = re.search(pattern, content, re.MULTILINE)

    return match.group(0).strip() if match else None


def extract_table_source_line(
    content: str,
    label: str,
) -> str | None:
    """Return the original table row matching a label."""

    for line in content.splitlines():

        if "|" not in line:
            continue

        cells = [
            cell.strip().replace("**", "")
            for cell in line.strip().strip("|").split("|")
        ]

        if len(cells) != 2:
            continue

        if cells[0].strip().lower() == label.lower():
            return line.strip()

    return None

def extract_transaction_source_line(
    content: str,
    date: str,
    description: str,
) -> str | None:
    """Return the original bank transaction row."""

    for line in content.splitlines():

        if not line.strip().startswith("|"):
            continue

        cells = [
            cell.strip().replace("**", "")
            for cell in line.strip().strip("|").split("|")
        ]

        if len(cells) != 4:
            continue

        if (
            cells[0] == date
            and cells[1].casefold() == description.casefold()
        ):
            return line.strip()

    return None


def parse_amount(value: str | None) -> int | None:
    """Convert a currency string into an integer amount."""

    if value is None:
        return None

    digits = re.sub(r"[^\d]", "", value)

    return int(digits) if digits else None


def extract_identity_fields(content: str) -> dict:
    """Extract structured fields from an identity document."""

    return {
        "full_name": extract_labeled_value(content, "Full Name"),
        "date_of_birth": extract_labeled_value(content, "Date of Birth"),
    }


def extract_salary_fields(content: str) -> dict:
    """Extract structured fields from a salary slip."""

    employee_name = extract_labeled_value(
        content, "Employee Name"
    )

    employer_name = extract_labeled_value(
        content, "Employer"
    )

    net_salary = extract_table_value(
        content, "Net Monthly Salary"
    )

    return {
        "employee_name": employee_name,
        "employer_name": employer_name,
        "net_monthly_salary": parse_amount(net_salary),
    }


def extract_bank_fields(content: str) -> dict:
    """Extract account details, balances, and transactions."""

    account_holder = extract_labeled_value(
        content, "Account Holder"
    )

    opening_balance = None
    closing_balance = None
    transactions = []

    for line in content.splitlines():

        if not line.strip().startswith("|"):
            continue

        cells = [
            cell.strip().replace("**", "")
            for cell in line.strip().strip("|").split("|")
        ]

        # Ignore headers and Markdown separator rows.
        if len(cells) != 4:
            continue

        date, description, transaction_type, amount = cells

        if date.lower() == "date":
            continue

        if set(date.replace("-", "")) == {" "}:
            continue

        transaction_type = transaction_type.strip().lower()
        parsed_amount = parse_amount(amount)

        if parsed_amount is None:
            continue

        if description.strip().lower() == "opening balance":
            opening_balance = parsed_amount

        elif description.strip().lower() == "closing balance":
            closing_balance = parsed_amount

        elif transaction_type in ("credit", "debit"):
            transactions.append({
                "date": date,
                "description": description,
                "transaction_type": transaction_type,
                "amount": parsed_amount,
            })

    return {
        "account_holder": account_holder,
        "opening_balance": opening_balance,
        "closing_balance": closing_balance,
        "transactions": transactions,
    }

from app.document_loader import (
    load_application_documents,
    get_metadata_value,
)

from app.models import EvidenceReference


def extract_application_fields(application_id: str) -> dict:
    """Extract structured information from all application documents."""

    documents = load_application_documents(application_id)

    identity_fields = extract_identity_fields(
        documents["identity_document.txt"]
    )

    salary_fields = extract_salary_fields(
        documents["salary_slip.txt"]
    )

    bank_fields = extract_bank_fields(
        documents["bank_statement.txt"]
    )

    evidence_references = []
    evidence_counter = 1

    salary_content = documents["salary_slip.txt"]
    bank_content = documents["bank_statement.txt"]

    salary_document_id = get_metadata_value(
        salary_content, "Document ID"
    )

    bank_document_id = get_metadata_value(
        bank_content, "Document ID"
    )

    # Evidence 1: Declared net salary.
    salary_source = extract_table_source_line(
        salary_content,
        "Net Monthly Salary",
    )

    if (
        salary_fields["net_monthly_salary"] is not None
        and salary_document_id
        and salary_source
    ):
        evidence_id = f"{application_id}-E{evidence_counter:03d}"

        evidence_references.append(
            EvidenceReference(
                evidence_id=evidence_id,
                document_id=salary_document_id,
                page_number=1,
                field_name="net_monthly_salary",
                extracted_value=str(
                    salary_fields["net_monthly_salary"]
                ),
                source_text=salary_source,
            )
        )

        salary_fields["net_monthly_salary_evidence_id"] = evidence_id

        evidence_counter += 1

    # Evidence 2: Employer credits in the bank statement.
    employer_name = salary_fields["employer_name"]

    if employer_name and bank_document_id:

        for transaction in bank_fields["transactions"]:

            is_employer_credit = (
                transaction["transaction_type"] == "credit"
                and transaction["description"].strip().casefold()
                == employer_name.strip().casefold()
            )

            if not is_employer_credit:
                continue

            transaction_source = extract_transaction_source_line(
                bank_content,
                transaction["date"],
                transaction["description"],
            )

            if not transaction_source:
                continue

            evidence_id = f"{application_id}-E{evidence_counter:03d}"

            evidence_references.append(
                EvidenceReference(
                    evidence_id=evidence_id,
                    document_id=bank_document_id,
                    page_number=1,
                    field_name="employer_credit",
                    extracted_value=str(transaction["amount"]),
                    source_text=transaction_source,
                )
            )

            transaction["evidence_id"] = evidence_id

            evidence_counter += 1

    return {
        "application_id": application_id,
        "identity": identity_fields,
        "salary": salary_fields,
        "bank_statement": bank_fields,
        "evidence_references": evidence_references,
    }
