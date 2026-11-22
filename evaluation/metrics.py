
def calculate_ratio(numerator: int, denominator: int):
    """Calculate a metric while handling undefined ratios."""
    if denominator == 0:
        return None

    return numerator / denominator


def calculate_f1(precision, recall):
    """Calculate the F1-score from precision and recall."""
    if precision is None or recall is None:
        return None

    if precision + recall == 0:
        return 0.0

    return (
        2 * precision * recall
        / (precision + recall)
    )


def calculate_classification_metrics(results):
    """Measure finding detection across evaluation cases."""

    true_positives = 0
    false_positives = 0
    false_negatives = 0
    true_negatives = 0

    finding_types = set()

    for result in results:
        finding_types.update(result["expected_findings"])
        finding_types.update(result["actual_findings"])

    for result in results:
        expected = set(result["expected_findings"])
        actual = set(result["actual_findings"])

        for finding_type in finding_types:
            expected_present = finding_type in expected
            actual_present = finding_type in actual

            if expected_present and actual_present:
                true_positives += 1
            elif actual_present and not expected_present:
                false_positives += 1
            elif expected_present and not actual_present:
                false_negatives += 1
            else:
                true_negatives += 1

    precision = calculate_ratio(
        true_positives,
        true_positives + false_positives,
    )

    recall = calculate_ratio(
        true_positives,
        true_positives + false_negatives,
    )

    false_positive_rate = calculate_ratio(
        false_positives,
        false_positives + true_negatives,
    )

    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "true_negatives": true_negatives,
        "precision": precision,
        "recall": recall,
        "f1_score": calculate_f1(precision, recall),
        "false_positive_rate": false_positive_rate,
    }


def calculate_evidence_metrics(results):
    """Measure evidence-reference correctness."""

    expected_evidence = set()
    actual_evidence = set()

    for result in results:
        case_id = result["case_id"]

        for finding_type, evidence_ids in result["expected_evidence"].items():
            for evidence_id in evidence_ids:
                expected_evidence.add(
                    (case_id, finding_type, evidence_id)
                )

        for finding_type, evidence_ids in result["actual_evidence"].items():
            for evidence_id in evidence_ids:
                actual_evidence.add(
                    (case_id, finding_type, evidence_id)
                )

    true_positives = len(expected_evidence & actual_evidence)
    false_positives = len(actual_evidence - expected_evidence)
    false_negatives = len(expected_evidence - actual_evidence)

    precision = calculate_ratio(
        true_positives,
        true_positives + false_positives,
    )

    recall = calculate_ratio(
        true_positives,
        true_positives + false_negatives,
    )

    return {
        "correct_references": true_positives,
        "incorrect_references": false_positives,
        "missing_references": false_negatives,
        "precision": precision,
        "recall": recall,
        "f1_score": calculate_f1(precision, recall),
    }


def calculate_abstention_metrics(results):
    """Measure whether the engine correctly abstains when verification is insufficient."""

    abstention_type = "salary_unable_to_verify"

    true_positives = 0
    false_positives = 0
    false_negatives = 0
    true_negatives = 0

    for result in results:
        expected = abstention_type in result["expected_findings"]
        actual = abstention_type in result["actual_findings"]

        if expected and actual:
            true_positives += 1
        elif actual and not expected:
            false_positives += 1
        elif expected and not actual:
            false_negatives += 1
        else:
            true_negatives += 1

    precision = calculate_ratio(
        true_positives,
        true_positives + false_positives,
    )

    recall = calculate_ratio(
        true_positives,
        true_positives + false_negatives,
    )

    return {
        "correct_abstentions": true_positives,
        "unnecessary_abstentions": false_positives,
        "missed_abstentions": false_negatives,
        "true_negatives": true_negatives,
        "precision": precision,
        "recall": recall,
    }


def calculate_all_metrics(results):
    """Calculate all NOIRTRACE evaluation metrics."""

    return {
        "finding_detection": calculate_classification_metrics(results),
        "evidence_quality": calculate_evidence_metrics(results),
        "abstention_quality": calculate_abstention_metrics(results),
    }
