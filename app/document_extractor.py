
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

from app.document_loader import load_application_documents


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

    return {
        "application_id": application_id,
        "identity": identity_fields,
        "salary": salary_fields,
        "bank_statement": bank_fields,
    }
