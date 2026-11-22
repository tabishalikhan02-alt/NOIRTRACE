

from app.verification_engine import verify_application_fields
from evaluation.dataset import EVALUATION_CASES
from evaluation.test_data import build_evaluation_inputs
from evaluation.metrics import calculate_all_metrics


def run_evaluation():
    """Run finding and evidence evaluations."""

    test_inputs = build_evaluation_inputs()
    results = []

    for case in EVALUATION_CASES:
        application_fields = test_inputs[case.case_id]

        findings = verify_application_fields(application_fields)

        actual_findings = sorted(
            finding.finding_type for finding in findings
        )

        expected_findings = sorted(case.expected_findings)

        finding_types_passed = actual_findings == expected_findings

        
        actual_evidence = {}

        for finding in findings:
            actual_evidence.setdefault(
                finding.finding_type, []
            ).extend(finding.evidence_ids)

        actual_evidence = {
            finding_type: sorted(set(evidence_ids))
            for finding_type, evidence_ids in actual_evidence.items()
        }


        expected_evidence = {
            finding_type: sorted(evidence_ids)
            for finding_type, evidence_ids
            in case.expected_evidence.items()
        }

        evidence_passed = actual_evidence == expected_evidence

        passed = finding_types_passed and evidence_passed

        results.append({
            "case_id": case.case_id,
            "description": case.description,
            "expected_findings": expected_findings,
            "actual_findings": actual_findings,
            "finding_types_passed": finding_types_passed,
            "expected_evidence": expected_evidence,
            "actual_evidence": actual_evidence,
            "evidence_passed": evidence_passed,
            "passed": passed,
        })

    return results


if __name__ == "__main__":
    evaluation_results = run_evaluation()

    print("\nNOIRTRACE — EVIDENCE QUALITY EVALUATION")
    print("=" * 60)

    for result in evaluation_results:
        status = "PASS" if result["passed"] else "FAIL"

        print(f"\n{result['case_id']} | {status}")
        print(f"Description: {result['description']}")

        print(
            f"Finding types: "
            f"{'PASS' if result['finding_types_passed'] else 'FAIL'}"
        )

        print(
            f"Evidence references: "
            f"{'PASS' if result['evidence_passed'] else 'FAIL'}"
        )

        if not result["evidence_passed"]:
            print(f"Expected evidence: {result['expected_evidence']}")
            print(f"Actual evidence:   {result['actual_evidence']}")

    passed_count = sum(
        result["passed"] for result in evaluation_results
    )

    total_count = len(evaluation_results)

    print("\n" + "=" * 60)
    print(f"RESULT: {passed_count}/{total_count} cases passed")

    metrics = calculate_all_metrics(evaluation_results)

    finding_metrics = metrics["finding_detection"]
    evidence_metrics = metrics["evidence_quality"]
    abstention_metrics = metrics["abstention_quality"]

    print("\n" + "=" * 60)
    print("NOIRTRACE — EVALUATION METRICS")
    print("=" * 60)

    print("\nFinding Detection")
    print(f"Precision: {finding_metrics['precision']}")
    print(f"Recall: {finding_metrics['recall']}")
    print(f"F1-score: {finding_metrics['f1_score']}")
    print(
        f"False-positive rate: "
        f"{finding_metrics['false_positive_rate']}"
    )

    print("\nEvidence Quality")
    print(f"Precision: {evidence_metrics['precision']}")
    print(f"Recall: {evidence_metrics['recall']}")
    print(f"F1-score: {evidence_metrics['f1_score']}")

    print("\nAbstention Quality")
    print(f"Correct abstentions: {abstention_metrics['correct_abstentions']}")
    print(f"Unnecessary abstentions: {abstention_metrics['unnecessary_abstentions']}")
    print(f"Missed abstentions: {abstention_metrics['missed_abstentions']}")
    print(f"Precision: {abstention_metrics['precision']}")
    print(f"Recall: {abstention_metrics['recall']}")

