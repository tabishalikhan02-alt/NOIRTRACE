
from pathlib import Path


# Locate the project's data directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SYNTHETIC_DATA_DIR = PROJECT_ROOT / "data" / "synthetic"


def load_application_documents(application_id: str) -> dict[str, str]:
    """
    Load all text documents belonging to an application.

    Returns:
        A dictionary containing document filenames and their text.
    """

    application_dir = SYNTHETIC_DATA_DIR / application_id

    if not application_dir.exists():
        raise FileNotFoundError(
            f"No documents found for application: {application_id}"
        )

    documents = {}

    for file_path in application_dir.glob("*.txt"):
        documents[file_path.name] = file_path.read_text(
            encoding="utf-8"
        )

    if not documents:
        raise FileNotFoundError(
            f"No text documents available for application: {application_id}"
        )

    return documents
