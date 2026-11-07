
from pathlib import Path
import re


# Project directory configuration
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SYNTHETIC_DATA_DIR = PROJECT_ROOT / "data" / "synthetic"


# Required documents for every loan application
REQUIRED_DOCUMENTS = {
    "identity_document.txt": "identity",
    "salary_slip.txt": "salary_slip",
    "bank_statement.txt": "bank_statement",
}


def get_metadata_value(content: str, label: str) -> str | None:
    """Extract a metadata value from a synthetic document."""

    pattern = rf"^\*\*{re.escape(label)}:\*\*\s*(.+)$"

    match = re.search(pattern, content, re.MULTILINE)

    return match.group(1).strip() if match else None


def normalize_document_type(document_type: str) -> str:
    """Normalize document types for consistent comparison."""

    return document_type.strip().lower().replace("_", " ")


def validate_application_documents(
    application_id: str,
    documents: dict[str, str],
) -> None:
    """Validate document presence, ownership, and types."""

    # Check for missing documents
    missing_documents = set(REQUIRED_DOCUMENTS) - set(documents)

    if missing_documents:
        raise ValueError(
            f"Missing required documents: {sorted(missing_documents)}"
        )

    # Check for unexpected documents
    unexpected_documents = set(documents) - set(REQUIRED_DOCUMENTS)

    if unexpected_documents:
        raise ValueError(
            f"Unexpected documents: {sorted(unexpected_documents)}"
        )

    seen_document_types = set()

    # Validate each document
    for filename, expected_type in REQUIRED_DOCUMENTS.items():

        content = documents[filename]

        actual_application_id = get_metadata_value(
            content, "Application ID"
        )

        actual_document_type = get_metadata_value(
            content, "Document Type"
        )

        # Validate application ownership
        if actual_application_id != application_id:
            raise ValueError(
                f"{filename} belongs to a different application."
            )

        # Ensure document type exists
        if actual_document_type is None:
            raise ValueError(
                f"Missing document type in {filename}."
            )

        # Normalize document types
        normalized_type = normalize_document_type(
            actual_document_type
        )

        normalized_expected_type = normalize_document_type(
            expected_type
        )

        # Validate document type
        if normalized_type != normalized_expected_type:
            raise ValueError(
                f"Invalid document type in {filename}."
            )

        # Check for duplicate document types
        if normalized_type in seen_document_types:
            raise ValueError(
                f"Duplicate document type: {actual_document_type}"
            )

        seen_document_types.add(normalized_type)


def load_application_documents(application_id: str) -> dict[str, str]:
    """Load and validate all documents for an application."""

    application_dir = SYNTHETIC_DATA_DIR / application_id

    if not application_dir.exists():
        raise FileNotFoundError(
            f"No documents found for application: {application_id}"
        )

    # Read all text documents
    documents = {
        file_path.name: file_path.read_text(encoding="utf-8")
        for file_path in application_dir.glob("*.txt")
    }

    if not documents:
        raise FileNotFoundError(
            f"No text documents available for application: {application_id}"
        )

    # Validate documents before returning them
    validate_application_documents(application_id, documents)

    return documents
