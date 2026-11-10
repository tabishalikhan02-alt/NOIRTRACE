
from pydantic import BaseModel


def retrieve_finding_evidence(
    evidence_id: str,
    finding: dict,
    evidence_references: list,
) -> dict:
    """
    Retrieve one evidence reference associated with a finding.
    """

    # Support both Pydantic models and dictionaries.
    if isinstance(finding, BaseModel):
        finding = finding.model_dump()

    allowed_evidence_ids = finding.get("evidence_ids", [])

    # Enforce the finding's evidence boundary.
    if evidence_id not in allowed_evidence_ids:
        raise PermissionError(
            f"Evidence {evidence_id} is not associated with this finding."
        )

    matching_evidence = []

    for evidence in evidence_references:

        if isinstance(evidence, BaseModel):
            evidence = evidence.model_dump()

        if evidence.get("evidence_id") == evidence_id:
            matching_evidence.append(evidence)

    if not matching_evidence:
        raise LookupError(
            f"Evidence reference {evidence_id} was not found."
        )

    if len(matching_evidence) > 1:
        raise ValueError(
            f"Duplicate evidence reference found: {evidence_id}"
        )

    return matching_evidence[0]
