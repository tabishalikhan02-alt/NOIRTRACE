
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
