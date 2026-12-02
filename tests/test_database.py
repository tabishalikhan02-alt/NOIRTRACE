
import sqlite3

from app.database import initialize_database


def test_initialize_database_creates_all_tables(tmp_path):
    # Create a temporary database path.
    db_path = tmp_path / "noirtrace_test.db"

    # Initialize all three repositories.
    initialize_database(db_path)

    # Verify that all expected tables exist.
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

    table_names = {row[0] for row in rows}

    expected_tables = {
        "verification_findings",
        "investigation_results",
        "review_decisions",
    }

    assert expected_tables.issubset(table_names)


def test_initialize_database_is_idempotent(tmp_path):
    db_path = tmp_path / "noirtrace_test.db"

    # Initializing twice should not cause errors.
    initialize_database(db_path)
    initialize_database(db_path)
