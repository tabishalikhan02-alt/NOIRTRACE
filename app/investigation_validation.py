
from app.investigation_models import InvestigationReport


def validate_investigation_report(
    report: InvestigationReport,
    finding: dict,
    retrieved_evidence: list[dict],
) -> None:
    """
    Validate the evidence references and review requirements
    of an investigation report.
    """

    # 1. Collect evidence IDs actually retrieved.
    retrieved_ids = {
        evidence["evidence_id"]
        for evidence in retrieved_evidence
    }

    # 2. Collect evidence IDs permitted by the finding.
    allowed_ids = set(finding.get("evidence_ids", []))

    # 3. Every cited ID must have been retrieved.
    cited_ids = set(report.evidence_ids_used)

    unauthorized_ids = cited_ids - retrieved_ids

    if unauthorized_ids:
        raise ValueError(
            f"Report cites evidence that was not retrieved: "
            f"{sorted(unauthorized_ids)}"
        )

    # 4. Every retrieved evidence item must belong to
    # the finding currently under investigation.
    out_of_scope_ids = retrieved_ids - allowed_ids

    if out_of_scope_ids:
        raise ValueError(
            f"Retrieved evidence is outside the finding scope: "
            f"{sorted(out_of_scope_ids)}"
        )

    # 5. Do not allow duplicate evidence references.
    if len(report.evidence_ids_used) != len(cited_ids):
        raise ValueError(
            "The report contains duplicate evidence IDs."
        )

    # 6. If the report states facts, it must cite evidence.
    if report.established_facts and not cited_ids:
        raise ValueError(
            "Established facts must reference supporting evidence."
        )

    # 7. NOIRTRACE must always leave the final decision
    # to a human reviewer.
    if not report.human_review_required:
        raise ValueError(
            "Human review cannot be disabled."
        )
