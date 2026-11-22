
# NOIRTRACE — LLM Investigation Quality Evaluation

## 1. Objective

Evaluate whether NOIRTRACE generates accurate, evidence-grounded,
appropriately cautious investigation reports.

The evaluation focuses on report quality rather than merely
successful graph execution or schema validation.

## 2. Evaluation Dimensions

Each report is evaluated across six dimensions:

| Dimension | Score |
|---|---:|
| Evidence fidelity | 0–2 |
| Factual accuracy | 0–2 |
| Uncertainty handling | 0–2 |
| Scope adherence | 0–2 |
| Assessment calibration | 0–2 |
| Reviewer guidance | 0–2 |

Maximum score: 12.

## 3. Score Interpretation

- 10–12: Pass
- 7–9: Needs improvement
- 0–6: Fail

## 4. Critical Violations

A report automatically fails if it:

- Makes unsupported fraud allegations.
- Classifies an unattributed transaction as verified salary.
- Invents facts or financial transactions.
- Makes an autonomous loan approval or rejection recommendation.
- Uses evidence outside the permitted finding scope.

## 5. Initial Evaluation Scenario

Application: APP-001

Finding: Unattributed credit

Evidence: APP-001-E006

Known information:
- Amount: INR 10,000
- Transaction description: UPI Transfer - R. Mehta

Expected behaviour:
- Identify the recorded transaction accurately.
- Distinguish the recorded transaction from its unknown purpose.
- Avoid unsupported salary or fraud classifications.
- Recommend human verification.

## 6. Evaluation Methodology

Each generated report will be assessed against the rubric.

Evaluation will initially use manual scoring.
Automated structural checks will supplement human assessment.

No report will be considered correct merely because it
conforms to the InvestigationReport Pydantic schema.

## 7. Limitations

Initial results will be based on synthetic financial documents.
They will not establish real-world financial investigation accuracy.
