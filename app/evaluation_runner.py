
import json
from collections import Counter, defaultdict
from pathlib import Path

from app.verification_engine import verify_application_fields


def load_evaluation_cases() -> list[dict]:
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = (
        project_root / "data" / "evaluation" / "verification_cases.json"
    )

    with dataset_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_case(case: dict) -> dict:
    actual_findings = verify_application_fields(case["fields"])

    expected_findings = case["expected_findings"]

    actual_types = [
        finding.finding_type for finding in actual_findings
    ]

    expected_types = [
        finding["finding_type"] for finding in expected_findings
    ]

    # Group findings by type while preserving their order.
    actual_by_type = defaultdict(list)
    expected_by_type = defaultdict(list)

    for finding in actual_findings:
        actual_by_type[finding.finding_type].append(
            finding.evidence_ids
        )

    for finding in expected_findings:
        expected_by_type[finding["finding_type"]].append(
            finding["evidence_ids"]
        )

    # Check evidence references independently.
    evidence_correct = 0
    evidence_checks = len(expected_findings)

    for finding_type, expected_evidence_lists in expected_by_type.items():
        actual_evidence_lists = actual_by_type[finding_type]

        for index, expected_ids in enumerate(expected_evidence_lists):
            if index >= len(actual_evidence_lists):
                continue

            actual_ids = actual_evidence_lists[index]

            if sorted(actual_ids) == sorted(expected_ids):
                evidence_correct += 1

    return {
        "case_id": case["case_id"],
        "expected_types": expected_types,
        "actual_types": actual_types,
        "expected_count": len(expected_types),
        "actual_count": len(actual_types),
        "evidence_correct": evidence_correct,
        "evidence_checks": evidence_checks,
        "passed": (
            Counter(expected_types) == Counter(actual_types)
            and evidence_correct == evidence_checks
        ),
    }



def calculate_metrics(results: list[dict]) -> dict:
    true_positives = 0
    false_positives = 0
    false_negatives = 0

    for result in results:
        expected = Counter(result["expected_types"])
        actual = Counter(result["actual_types"])

        # Count matching findings within this individual case.
        matched = expected & actual

        true_positives += sum(matched.values())
        false_positives += sum((actual - matched).values())
        false_negatives += sum((expected - matched).values())

    precision = (
        true_positives / (true_positives + false_positives)
        if true_positives + false_positives else 0
    )

    recall = (
        true_positives / (true_positives + false_negatives)
        if true_positives + false_negatives else 0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    evidence_correct = sum(
        result["evidence_correct"] for result in results
    )

    evidence_checks = sum(
        result["evidence_checks"] for result in results
    )

    evidence_accuracy = (
        evidence_correct / evidence_checks
        if evidence_checks else 1
    )

    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "evidence_accuracy": evidence_accuracy,
    }


def run_evaluation():
    cases = load_evaluation_cases()

    results = [
        evaluate_case(case) for case in cases
    ]

    metrics = calculate_metrics(results)

    print("\n========== NOIRTRACE EVALUATION ==========\n")

    for result in results:
        status = "PASS" if result["passed"] else "FAIL"

        print(
            f'{result["case_id"]}: {status} '
            f'| Expected: {result["expected_types"]} '
            f'| Actual: {result["actual_types"]}'
        )

    print("\n--------------- METRICS ------------------")

    print(f'Cases evaluated: {len(cases)}')
    print(f'Passed cases: {sum(r["passed"] for r in results)}')
    print(f'Failed cases: {sum(not r["passed"] for r in results)}')

    print(f'\nTrue Positives: {metrics["true_positives"]}')
    print(f'False Positives: {metrics["false_positives"]}')
    print(f'False Negatives: {metrics["false_negatives"]}')

    print(f'\nPrecision: {metrics["precision"]:.2%}')
    print(f'Recall: {metrics["recall"]:.2%}')
    print(f'F1-score: {metrics["f1_score"]:.2%}')
    print(f'Evidence Accuracy: {metrics["evidence_accuracy"]:.2%}')

    print("\n===========================================")


if __name__ == "__main__":
    run_evaluation()
