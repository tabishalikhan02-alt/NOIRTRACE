
import sqlite3
from pathlib import Path

from app.models import ReviewDecision
from app.api_models import ReviewHistoryRecord


class ReviewRepository:

    def __init__(self, db_path: str):
        self.db_path = str(db_path)

        Path(self.db_path).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize_database()

    def initialize_database(self):
        """Create the review history table if it doesn't exist."""

        with sqlite3.connect(self.db_path) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS review_decisions (
                    review_id TEXT PRIMARY KEY,
                    application_id TEXT NOT NULL,
                    finding_id TEXT NOT NULL,
                    reviewer_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    reasoning TEXT NOT NULL,
                    reviewed_at TEXT NOT NULL
                )
            """)

    def save_review_decision(
        self,
        decision: ReviewDecision,
    ) -> None:
        """Persist a review decision."""

        with sqlite3.connect(self.db_path) as connection:
            connection.execute(
                """
                INSERT INTO review_decisions (
                    review_id,
                    application_id,
                    finding_id,
                    reviewer_id,
                    action,
                    reasoning,
                    reviewed_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    decision.review_id,
                    decision.application_id,
                    decision.finding_id,
                    decision.reviewer_id,
                    decision.action.value,
                    decision.reasoning,
                    decision.reviewed_at.isoformat(),
                ),
            )

    def get_review_history(
        self,
        application_id: str,
        finding_id: str | None = None,
    ) -> list[ReviewHistoryRecord]:
        """Retrieve review history for an application or finding."""

        query = """
            SELECT *
            FROM review_decisions
            WHERE application_id = ?
        """

        parameters = [application_id]

        if finding_id is not None:
            query += " AND finding_id = ?"
            parameters.append(finding_id)

        query += " ORDER BY reviewed_at ASC, review_id ASC"

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                query,
                parameters,
            ).fetchall()

        return [
            ReviewHistoryRecord.model_validate(dict(row))
            for row in rows
        ]

    def get_latest_review(
        self,
        application_id: str,
        finding_id: str,
    ) -> ReviewDecision | None:

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row

            row = connection.execute(
                """
                SELECT *
                FROM review_decisions
                WHERE application_id = ?
                AND finding_id = ?
                ORDER BY reviewed_at DESC, review_id DESC
                LIMIT 1
                """,
                (application_id, finding_id),
            ).fetchone()

        if row is None:
            return None

        return ReviewDecision.model_validate(dict(row))