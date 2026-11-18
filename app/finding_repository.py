
import json
import sqlite3

from pathlib import Path

from app.models import VerificationFinding


class FindingRepository:

    def __init__(self, db_path: str):
        self.db_path = str(db_path)

        Path(self.db_path).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize_database()

    
    def initialize_database(self):
        """Create the findings table if it doesn't exist."""

        with sqlite3.connect(self.db_path) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS verification_findings (
                    finding_id TEXT PRIMARY KEY,
                    application_id TEXT NOT NULL,
                    finding_type TEXT NOT NULL,
                    description TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    evidence_ids TEXT NOT NULL,
                    requires_review INTEGER NOT NULL
                )
            """)
    
    
    def save_findings(
        self,
        findings: list[VerificationFinding],
    ) -> None:
        """Persist verification findings, updating existing IDs."""

        with sqlite3.connect(self.db_path) as connection:
            for finding in findings:
                connection.execute(
                    """
                    INSERT INTO verification_findings (
                        finding_id,
                        application_id,
                        finding_type,
                        description,
                        severity,
                        evidence_ids,
                        requires_review
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)

                    ON CONFLICT(finding_id) DO UPDATE SET
                        finding_type = excluded.finding_type,
                        description = excluded.description,
                        severity = excluded.severity,
                        evidence_ids = excluded.evidence_ids,
                        requires_review = excluded.requires_review
                    """,
                    (
                        finding.finding_id,
                        finding.application_id,
                        finding.finding_type,
                        finding.description,
                        finding.severity.value,
                        json.dumps(finding.evidence_ids),
                        int(finding.requires_review),
                    ),
                )


    def get_findings(
        self,
        application_id: str,
    ) -> list[VerificationFinding]:
        """Retrieve verification findings for an application."""

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                """
                SELECT *
                FROM verification_findings
                WHERE application_id = ?
                ORDER BY finding_id ASC
                """,
                (application_id,),
            ).fetchall()

        return [
            VerificationFinding(
                finding_id=row["finding_id"],
                application_id=row["application_id"],
                finding_type=row["finding_type"],
                description=row["description"],
                severity=row["severity"],
                evidence_ids=json.loads(row["evidence_ids"]),
                requires_review=bool(row["requires_review"]),
            )
            for row in rows
        ]
