
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "data" / "noirtrace.db"


from app.finding_repository import FindingRepository
from app.investigation_repository import InvestigationRepository
from app.review_repository import ReviewRepository


def initialize_database(db_path=DATABASE_PATH):
    """Initialize all NOIRTRACE database tables."""

    FindingRepository(str(db_path))
    InvestigationRepository(str(db_path))
    ReviewRepository(str(db_path))
