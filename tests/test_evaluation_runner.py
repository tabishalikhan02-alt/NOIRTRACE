
from app.evaluation_runner import (
    calculate_metrics,
    evaluate_case,
    load_evaluation_cases,
)


def test_all_evaluation_cases_pass():
    cases = load_evaluation_cases()

    results = [evaluate_case(case) for case in cases]

    assert len(results) == 10
    assert all(result["passed"] for result in results)


def test_metrics_calculate_correctly():
    results = [
        {
            "expected_types": ["salary_credit_mismatch"],
            "actual_types": ["salary_credit_mismatch"],
            "evidence_correct": 1,
            "evidence_checks": 1,
        },
        {
            "expected_types": ["unattributed_credit"],
            "actual_types": [],
            "evidence_correct": 0,
            "evidence_checks": 1,
        },
        {
            "expected_types": [],
            "actual_types": ["identity_name_mismatch"],
            "evidence_correct": 0,
            "evidence_checks": 0,
        },
    ]

    metrics = calculate_metrics(results)

    assert metrics["true_positives"] == 1
    assert metrics["false_positives"] == 1
    assert metrics["false_negatives"] == 1

    assert metrics["precision"] == 0.5
    assert metrics["recall"] == 0.5
    assert metrics["f1_score"] == 0.5

    assert metrics["evidence_accuracy"] == 0.5


def test_findings_cannot_match_across_different_cases():
    results = [
        {
            "expected_types": ["salary_credit_mismatch"],
            "actual_types": [],
            "evidence_correct": 0,
            "evidence_checks": 1,
        },
        {
            "expected_types": [],
            "actual_types": ["salary_credit_mismatch"],
            "evidence_correct": 0,
            "evidence_checks": 0,
        },
    ]

    metrics = calculate_metrics(results)

    assert metrics["true_positives"] == 0
    assert metrics["false_positives"] == 1
    assert metrics["false_negatives"] == 1
