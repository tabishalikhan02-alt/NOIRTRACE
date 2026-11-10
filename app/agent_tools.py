
from langchain_core.tools import tool

from app.evidence_tools import retrieve_finding_evidence


def create_evidence_retrieval_tool(
    finding: dict,
    evidence_references: list[dict],
):
    """
    Create an evidence retrieval tool scoped to one finding.
    """

    @tool
    def retrieve_evidence(evidence_id: str) -> dict:
        """
        Retrieve a specific evidence reference associated
        with the finding currently under investigation.
        """
        return retrieve_finding_evidence(
            evidence_id=evidence_id,
            finding=finding,
            evidence_references=evidence_references,
        )

    return retrieve_evidence
