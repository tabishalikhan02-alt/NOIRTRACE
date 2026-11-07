
from app.document_loader import load_application_documents


def test_load_application_documents():
    documents = load_application_documents("APP-001")

    assert len(documents) == 3

    assert "identity_document.txt" in documents
    assert "salary_slip.txt" in documents
    assert "bank_statement.txt" in documents

    assert "Ananya Sharma" in documents["identity_document.txt"]
    assert "45000" in documents["salary_slip.txt"].replace(",", "")


def test_loaded_bank_statement_contains_transactions():
    documents = load_application_documents("APP-001")

    assert "Northstar Technologies" in documents["bank_statement.txt"]

import pytest

from app.document_loader import (
    load_application_documents,
    validate_application_documents,
)


def test_load_application_documents():
    documents = load_application_documents("APP-001")

    assert len(documents) == 3
    assert "identity_document.txt" in documents
    assert "salary_slip.txt" in documents
    assert "bank_statement.txt" in documents

    assert "Ananya Sharma" in documents["identity_document.txt"]
    assert "45000" in documents["salary_slip.txt"].replace(",", "")


def test_loaded_bank_statement_contains_transactions():
    documents = load_application_documents("APP-001")

    assert "Northstar Technologies" in documents["bank_statement.txt"]


def test_validation_rejects_missing_document():
    documents = {
        "identity_document.txt": "**Application ID:** APP-001\n**Document Type:** identity",
        "salary_slip.txt": "**Application ID:** APP-001\n**Document Type:** salary_slip",
    }

    with pytest.raises(ValueError, match="Missing required documents"):
        validate_application_documents("APP-001", documents)


def test_validation_rejects_wrong_application_id():
    documents = {
        "identity_document.txt": "**Application ID:** APP-002\n**Document Type:** identity",
        "salary_slip.txt": "**Application ID:** APP-001\n**Document Type:** salary_slip",
        "bank_statement.txt": "**Application ID:** APP-001\n**Document Type:** bank_statement",
    }

    with pytest.raises(ValueError, match="different application"):
        validate_application_documents("APP-001", documents)


def test_validation_rejects_wrong_document_type():
    documents = {
        "identity_document.txt": "**Application ID:** APP-001\n**Document Type:** salary_slip",
        "salary_slip.txt": "**Application ID:** APP-001\n**Document Type:** salary_slip",
        "bank_statement.txt": "**Application ID:** APP-001\n**Document Type:** bank_statement",
    }

    with pytest.raises(ValueError, match="Invalid document type"):
        validate_application_documents("APP-001", documents)


def test_validation_rejects_unexpected_document():
    documents = {
        "identity_document.txt": "**Application ID:** APP-001\n**Document Type:** identity",
        "salary_slip.txt": "**Application ID:** APP-001\n**Document Type:** salary_slip",
        "bank_statement.txt": "**Application ID:** APP-001\n**Document Type:** bank_statement",
        "unknown.txt": "Unexpected document",
    }

    with pytest.raises(ValueError, match="Unexpected documents"):
        validate_application_documents("APP-001", documents)
