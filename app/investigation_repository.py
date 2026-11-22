import json
import sqlite3

from pathlib import Path

from app.investigation_models import InvestigationReport

class InvestigationRepository:

    def __init__(self, db_path: str):
        self.db_path = str(db_path)

        Path(self.db_path).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize_database()

    def initialize_database(self):
        """Create the investigation results table if it doesn't exist."""

        with sqlite3.connect(self.db_path) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS investigation_results (
                    finding_id TEXT PRIMARY KEY,
                    application_id TEXT NOT NULL,
                    investigation_status TEXT NOT NULL,
                    investigation_report TEXT,
                    retrieved_evidence TEXT NOT NULL,
                    tool_calls INTEGER NOT NULL,
                    errors TEXT NOT NULL,
                    failure_stage TEXT NOT NULL
                )
            """)

    def save_result(self, result: dict) -> None:
        """Persist an investigation result, updating an existing finding."""

        report = result.get("investigation_report")

        if isinstance(report, InvestigationReport):
            report_data = report.model_dump(mode="json")
        else:
            report_data = report

        with sqlite3.connect(self.db_path) as connection:
            connection.execute(
                """
                INSERT INTO investigation_results (
                    finding_id,
                    application_id,
                    investigation_status,
                    investigation_report,
                    retrieved_evidence,
                    tool_calls,
                    errors,
                    failure_stage
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)

                ON CONFLICT(finding_id) DO UPDATE SET
                    application_id = excluded.application_id,
                    investigation_status = excluded.investigation_status,
                    investigation_report = excluded.investigation_report,
                    retrieved_evidence = excluded.retrieved_evidence,
                    tool_calls = excluded.tool_calls,
                    errors = excluded.errors,
                    failure_stage = excluded.failure_stage
                """,
                (
                    result["finding_id"],
                    result["application_id"],
                    result["investigation_status"],
                    json.dumps(report_data) if report_data is not None else None,
                    json.dumps(result["retrieved_evidence"]),
                    result["tool_calls"],
                    json.dumps(result["errors"]),
                    result["failure_stage"],
                ),
            )

    def get_results(self, application_id: str) -> list[dict]:
        """Retrieve investigation results for an application."""

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                """
                SELECT *
                FROM investigation_results
                WHERE application_id = ?
                ORDER BY finding_id ASC
                """,
                (application_id,),
            ).fetchall()

        results = []

        for row in rows:
            report_data = (
                json.loads(row["investigation_report"])
                if row["investigation_report"] is not None
                else None
            )

            report = (
                InvestigationReport.model_validate(report_data)
                if report_data is not None
                else None
            )

            results.append({
                "finding_id": row["finding_id"],
                "application_id": row["application_id"],
                "investigation_status": row["investigation_status"],
                "investigation_report": report,
                "retrieved_evidence": json.loads(row["retrieved_evidence"]),
                "tool_calls": row["tool_calls"],
                "errors": json.loads(row["errors"]),
                "failure_stage": row["failure_stage"],
            })

        return results