

from app.document_loader import load_application_documents
from app.document_extractor import extract_bank_fields
from app.document_extractor import extract_application_fields
from app.document_extractor import (
    extract_identity_fields,
    extract_salary_fields,
    extract_labeled_value,
    parse_amount,
)


def test_extract_identity_fields():
    documents = load_application_documents("APP-001")

    result = extract_identity_fields(
        documents["identity_document.txt"]
    )

    assert result["full_name"] == "Ananya Sharma"
    assert result["date_of_birth"] == "14 August 2001"


def test_extract_salary_fields():
    documents = load_application_documents("APP-001")

    result = extract_salary_fields(
        documents["salary_slip.txt"]
    )

    assert result["employee_name"] == "Ananya Sharma"
    assert result["employer_name"] == "Northstar Technologies"
    assert result["net_monthly_salary"] == 45000


def test_extract_labeled_value_returns_none_for_missing_label():
    result = extract_labeled_value(
        "**Full Name:** Ananya Sharma",
        "Employer"
    )

    assert result is None


def test_parse_amount_with_indian_currency_format():
    assert parse_amount("₹45,000") == 45000


def test_parse_amount_returns_none_for_missing_value():
    assert parse_amount(None) is None


def test_extract_bank_fields():
    documents = load_application_documents("APP-001")

    result = extract_bank_fields(
        documents["bank_statement.txt"]
    )

    assert result["account_holder"] == "Ananya Sharma"
    assert result["opening_balance"] == 20000
    assert result["closing_balance"] == 50000
    assert len(result["transactions"]) == 4


def test_bank_statement_credit_and_debit_totals():
    documents = load_application_documents("APP-001")

    result = extract_bank_fields(
        documents["bank_statement.txt"]
    )

    credits = sum(
        transaction["amount"]
        for transaction in result["transactions"]
        if transaction["transaction_type"] == "credit"
    )

    debits = sum(
        transaction["amount"]
        for transaction in result["transactions"]
        if transaction["transaction_type"] == "debit"
    )

    assert credits == 45000
    assert debits == 15000


def test_bank_statement_balance_reconciliation():
    documents = load_application_documents("APP-001")

    result = extract_bank_fields(
        documents["bank_statement.txt"]
    )

    credits = sum(
        transaction["amount"]
        for transaction in result["transactions"]
        if transaction["transaction_type"] == "credit"
    )

    debits = sum(
        transaction["amount"]
        for transaction in result["transactions"]
        if transaction["transaction_type"] == "debit"
    )

    calculated_balance = (
        result["opening_balance"] + credits - debits
    )

    assert calculated_balance == result["closing_balance"]


def test_extract_application_fields():
    result = extract_application_fields("APP-001")

    assert result["application_id"] == "APP-001"

    assert result["identity"]["full_name"] == "Ananya Sharma"

    assert result["salary"]["net_monthly_salary"] == 45000

    assert result["bank_statement"]["account_holder"] == "Ananya Sharma"

    assert len(result["bank_statement"]["transactions"]) == 4



