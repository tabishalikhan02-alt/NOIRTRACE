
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
    """Extract structured information and generate evidence references."""

    documents = load_application_documents(application_id)

    identity_content = documents["identity_document.txt"]
    salary_content = documents["salary_slip.txt"]
    bank_content = documents["bank_statement.txt"]

    identity_fields = extract_identity_fields(identity_content)
    salary_fields = extract_salary_fields(salary_content)
    bank_fields = extract_bank_fields(bank_content)

    evidence_references = []
    evidence_counter = 1

    identity_document_id = get_metadata_value(
        identity_content, "Document ID"
    )
    salary_document_id = get_metadata_value(
        salary_content, "Document ID"
    )
    bank_document_id = get_metadata_value(
        bank_content, "Document ID"
    )

    def add_evidence(
        document_id: str,
        field_name: str,
        extracted_value: str,
        source_text: str,
    ) -> str:
        """Create an evidence reference and return its ID."""

        nonlocal evidence_counter

        evidence_id = f"{application_id}-E{evidence_counter:03d}"

        evidence_references.append(
            EvidenceReference(
                evidence_id=evidence_id,
                document_id=document_id,
                page_number=1,
                field_name=field_name,
                extracted_value=extracted_value,
                source_text=source_text,
            )
        )

        evidence_counter += 1

        return evidence_id

    # Evidence 1: Declared net salary.
    salary_source = extract_table_source_line(
        salary_content, "Net Monthly Salary"
    )

    if (
        salary_fields["net_monthly_salary"] is not None
        and salary_document_id
        and salary_source
    ):
        salary_fields["net_monthly_salary_evidence_id"] = add_evidence(
            salary_document_id,
            "net_monthly_salary",
            str(salary_fields["net_monthly_salary"]),
            salary_source,
        )

    # Evidence 2: Employer credit.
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

            transaction["evidence_id"] = add_evidence(
                bank_document_id,
                "employer_credit",
                str(transaction["amount"]),
                transaction_source,
            )

    # Evidence 3: Identity document full name.
    identity_source = extract_labeled_source_line(
        identity_content, "Full Name"
    )

    if (
        identity_fields["full_name"]
        and identity_document_id
        and identity_source
    ):
        identity_fields["full_name_evidence_id"] = add_evidence(
            identity_document_id,
            "full_name",
            identity_fields["full_name"],
            identity_source,
        )

    # Evidence 4: Salary slip employee name.
    employee_name_source = extract_labeled_source_line(
        salary_content, "Employee Name"
    )

    if (
        salary_fields["employee_name"]
        and salary_document_id
        and employee_name_source
    ):
        salary_fields["employee_name_evidence_id"] = add_evidence(
            salary_document_id,
            "employee_name",
            salary_fields["employee_name"],
            employee_name_source,
        )

    # Evidence 5: Bank account holder.
    account_holder_source = extract_labeled_source_line(
        bank_content, "Account Holder"
    )

    if (
        bank_fields["account_holder"]
        and bank_document_id
        and account_holder_source
    ):
        bank_fields["account_holder_evidence_id"] = add_evidence(
            bank_document_id,
            "account_holder",
            bank_fields["account_holder"],
            account_holder_source,
        )

    # Evidence 6 onwards: Other credit transactions.
    # These may later be investigated as unattributed credits.
    if bank_document_id:
        for transaction in bank_fields["transactions"]:

            if transaction["transaction_type"] != "credit":
                continue

            # Employer credits already have evidence.
            if transaction.get("evidence_id"):
                continue

            transaction_source = extract_transaction_source_line(
                bank_content,
                transaction["date"],
                transaction["description"],
            )

            if not transaction_source:
                continue

            transaction["evidence_id"] = add_evidence(
                bank_document_id,
                "credit_transaction",
                str(transaction["amount"]),
                transaction_source,
            )

    return {
        "application_id": application_id,
        "identity": identity_fields,
        "salary": salary_fields,
        "bank_statement": bank_fields,
        "evidence_references": evidence_references,
    }
