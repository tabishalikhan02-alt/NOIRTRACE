

from dataclasses import dataclass


@dataclass
class EvaluationCase:
    """Define one expected verification-engine scenario."""

    case_id: str
    description: str
    scenario_type: str
    expected_findings: list[str]
    expected_evidence: dict[str, list[str]]


EVALUATION_CASES = [
    EvaluationCase(
        case_id="EV-001",
        description="All applicant details and financial information are consistent.",
        scenario_type="consistent_documents",
        expected_findings=[],
        expected_evidence={},
    ),
    EvaluationCase(
        case_id="EV-002",
        description="Applicant names differ across the submitted documents.",
        scenario_type="identity_mismatch",
        expected_findings=["identity_name_mismatch"],
        expected_evidence={
            "identity_name_mismatch": ["E001", "E002", "E004"]
        },
    ),
    EvaluationCase(
        case_id="EV-003",
        description="Declared salary is higher than the identified employer credit.",
        scenario_type="salary_mismatch",
        expected_findings=["salary_credit_mismatch"],
        expected_evidence={
            "salary_credit_mismatch": ["E003", "E005"]
        },
    ),
    EvaluationCase(
        case_id="EV-004",
        description="An additional UPI credit has no established salary relationship.",
        scenario_type="unattributed_credit",
        expected_findings=["unattributed_credit"],
        expected_evidence={
            "unattributed_credit": ["E006"]
        },
    ),
    EvaluationCase(
        case_id="EV-005",
        description="Employer names differ only in their legal suffix formatting.",
        scenario_type="employer_name_normalization",
        expected_findings=[],
        expected_evidence={},
    ),
    EvaluationCase(
        case_id="EV-006",
        description="Applicant names differ in capitalization and whitespace only.",
        scenario_type="name_normalization",
        expected_findings=[],
        expected_evidence={},
    ),
    EvaluationCase(
        case_id="EV-007",
        description="The applicant's name is missing from the salary slip.",
        scenario_type="missing_identity_name",
        expected_findings=["missing_identity_information"],
        expected_evidence={
            "missing_identity_information": ["E001", "E002", "E004"]
        },
    ),
    EvaluationCase(
        case_id="EV-008",
        description="A similar but different employer name must not be automatically matched.",
        scenario_type="employer_name_mismatch",
        expected_findings=[
            "salary_unable_to_verify",
            "unattributed_credit",
        ],
        expected_evidence={
            "salary_unable_to_verify": ["E003"],
            "unattributed_credit": ["E005"],
        },
    ),
    EvaluationCase(
        case_id="EV-009",
        description="Two employer credits together equal the declared salary.",
        scenario_type="multiple_salary_credits",
        expected_findings=[],
        expected_evidence={},
    ),
    EvaluationCase(
        case_id="EV-010",
        description="Two employer credits together are lower than the declared salary.",
        scenario_type="multiple_credit_mismatch",
        expected_findings=["salary_credit_mismatch"],
        expected_evidence={
            "salary_credit_mismatch": ["E003", "E005", "E006"]
        },
    ),

    EvaluationCase(
        case_id="EV-011",
        description="The declared salary amount is missing.",
        scenario_type="missing_declared_salary",
        expected_findings=["salary_unable_to_verify"],
        expected_evidence={
            "salary_unable_to_verify": ["E003", "E005"]
        },
    ),
    EvaluationCase(
        case_id="EV-012",
        description="The bank statement contains no transactions.",
        scenario_type="empty_transactions",
        expected_findings=["salary_unable_to_verify"],
        expected_evidence={
            "salary_unable_to_verify": ["E003"]
        },
    ),
    EvaluationCase(
        case_id="EV-013",
        description="The identified employer credit has a missing amount.",
        scenario_type="missing_credit_amount",
        expected_findings=["salary_unable_to_verify"],
        expected_evidence={
            "salary_unable_to_verify": ["E003", "E005"]
        },
    ),
    EvaluationCase(
        case_id="EV-014",
        description="The identified employer credit has a non-numeric amount.",
        scenario_type="non_numeric_credit_amount",
        expected_findings=["salary_unable_to_verify"],
        expected_evidence={
            "salary_unable_to_verify": ["E003", "E005"]
        },
    ),
    EvaluationCase(
        case_id="EV-015",
        description="An employer credit has no evidence ID but its amount differs from the declared salary.",
        scenario_type="missing_transaction_evidence",
        expected_findings=["salary_credit_mismatch"],
        expected_evidence={
            "salary_credit_mismatch": ["E003"]
        },
    ),
    EvaluationCase(
        case_id="EV-016",
        description="The applicant's name is missing from the identity document.",
        scenario_type="missing_identity_name",
        expected_findings=["missing_identity_information"],
        expected_evidence={
            "missing_identity_information": ["E001", "E002", "E004"]
        },
    ),
    EvaluationCase(
        case_id="EV-017",
        description="The employer name is blank and the credit cannot be attributed to an employer.",
        scenario_type="blank_employer_name",
        expected_findings=[
            "salary_unable_to_verify",
            "unattributed_credit",
        ],
        expected_evidence={
            "salary_unable_to_verify": ["E003"],
            "unattributed_credit": ["E005"],
        },
    ),
    EvaluationCase(
        case_id="EV-018",
        description="The employer transaction has a blank description.",
        scenario_type="blank_transaction_description",
        expected_findings=[
            "salary_unable_to_verify",
            "unattributed_credit",
        ],
        expected_evidence={
            "salary_unable_to_verify": ["E003"],
            "unattributed_credit": ["E005"],
        },
    ),
    EvaluationCase(
        case_id="EV-019",
        description="A transaction from the employer is classified as a debit rather than a credit.",
        scenario_type="employer_debit_transaction",
        expected_findings=["salary_unable_to_verify"],
        expected_evidence={
            "salary_unable_to_verify": ["E003"]
        },
    ),
    EvaluationCase(
        case_id="EV-020",
        description="Employer names with capitalization and whitespace differences are matched correctly.",
        scenario_type="employer_case_whitespace_normalization",
        expected_findings=[],
        expected_evidence={},
    ),
    EvaluationCase(
        case_id="EV-021",
        description="The bank account holder's name differs from the other applicant documents.",
        scenario_type="bank_identity_mismatch",
        expected_findings=["identity_name_mismatch"],
        expected_evidence={
            "identity_name_mismatch": ["E001", "E002", "E004"]
        },
    ),
    EvaluationCase(
        case_id="EV-022",
        description="An employer credit matches the declared salary while an unrelated debit from the same employer is ignored.",
        scenario_type="employer_debit_ignored",
        expected_findings=[],
        expected_evidence={},
    ),
    EvaluationCase(
        case_id="EV-023",
        description="An identified employer credit of zero differs from the declared salary.",
        scenario_type="zero_employer_credit",
        expected_findings=["salary_credit_mismatch"],
        expected_evidence={
            "salary_credit_mismatch": ["E003", "E005"]
        },
    ),
    EvaluationCase(
        case_id="EV-024",
        description="A numeric floating-point employer credit matches the declared salary.",
        scenario_type="float_credit_amount",
        expected_findings=[],
        expected_evidence={},
    ),
    EvaluationCase(
        case_id="EV-025",
        description="One of multiple employer credits has a missing amount, making the total unverifiable.",
        scenario_type="multiple_credits_incomplete_amount",
        expected_findings=["salary_unable_to_verify"],
        expected_evidence={
            "salary_unable_to_verify": ["E003", "E005", "E006"]
        },
    ),
]

    
