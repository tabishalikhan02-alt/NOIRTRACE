
# NOIRTRACE — Evaluation Methodology

## Objective

Evaluate the deterministic verification engine for finding detection, evidence-reference correctness, and appropriate abstention when information is insufficient.

## Evaluation Dataset

The evaluation dataset contains 25 controlled synthetic scenarios (EV-001 to EV-025).

Scenarios cover:

- Identity mismatches and name normalization
- Employer-name normalization and matching
- Salary reconciliation across multiple transactions
- Missing, malformed, and zero transaction amounts
- Unattributed credits and debit handling
- Missing evidence references
- Insufficient information and abstention

## Evaluation Dimensions

### 1. Finding Detection

Measures whether the verification engine identifies the expected finding types.

Metrics:
- Precision
- Recall
- F1-score
- False-positive rate

### 2. Evidence Quality

Checks whether findings reference the expected evidence IDs.

Metrics:
- Evidence precision
- Evidence recall
- Evidence F1-score

### 3. Abstention Quality

Evaluates whether the engine correctly returns `salary_unable_to_verify` when salary verification is not sufficiently supported.

Metrics:
- Correct abstentions
- Unnecessary abstentions
- Missed abstentions
- Abstention precision and recall

## Results

| Evaluation dimension | Result |
|---|---:|
| Scenarios passed | 25/25 |
| Finding precision | 1.00 |
| Finding recall | 1.00 |
| Finding F1-score | 1.00 |
| False-positive rate | 0.00 |
| Evidence precision | 1.00 |
| Evidence recall | 1.00 |
| Evidence F1-score | 1.00 |
| Correct abstentions | 9 |
| Unnecessary abstentions | 0 |
| Missed abstentions | 0 |

## Execution

Run the evaluation:

```bash
python -m evaluation.runner
```

Run automated evaluation tests:

```bash
python -m pytest tests/test_evaluation.py -v
```

Run the complete test suite:

```bash
python -m pytest -v
```

## Limitations

- The dataset consists of controlled synthetic inputs.
- Expected outcomes are manually defined.
- These results do not establish performance on real-world financial documents.
- The evaluation covers deterministic verification, not document-extraction accuracy or LLM investigation quality.
- Perfect scores on this dataset should not be interpreted as universal accuracy.

## Next Evaluation Stage

Evaluate the LangGraph investigation workflow, including evidence retrieval, tool-use behavior, report validation, failure handling, and investigation quality.
