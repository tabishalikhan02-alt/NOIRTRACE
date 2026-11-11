
from typing import Literal

from pydantic import BaseModel, Field


class InvestigationReport(BaseModel):
    summary: str = Field(
        description="A concise summary of the investigation."
    )

    established_facts: list[str] = Field(
        description="Facts directly supported by retrieved evidence."
    )

    unknowns: list[str] = Field(
        description="Questions that the available evidence cannot answer."
    )

    assessment: Literal[
        "supported_discrepancy",
        "insufficient_evidence",
        "no_discrepancy_identified",
    ]

    evidence_ids_used: list[str] = Field(
        description="Evidence IDs supporting the investigation."
    )

    human_review_required: bool = True

    reviewer_guidance: str = Field(
        description="What the human reviewer should verify next."
    )
