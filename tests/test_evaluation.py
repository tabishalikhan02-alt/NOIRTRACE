
from evaluation.runner import run_evaluation


def test_all_evaluation_cases_pass():
    results = run_evaluation()

    failed_cases = [
        result["case_id"]
        for result in results
        if not result["passed"]
    ]

    assert not failed_cases, (
        f"Evaluation failures: {failed_cases}"
    )


def test_evaluation_dataset_contains_25_cases():
    results = run_evaluation()

    assert len(results) == 25
