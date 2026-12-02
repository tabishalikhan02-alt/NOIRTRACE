
from app.document_extractor import extract_application_fields
from app.verification_engine import verify_application_fields
from app.investigation_llm import generate_investigation_report
from app.evidence_tools import retrieve_finding_evidence


# STEP 1: Extract application data and evidence
result = extract_application_fields("APP-001")


# STEP 2: Prepare fields for deterministic verification
fields = {
    "application_id": result["application_id"],
    "identity": result["identity"],
    "salary": result["salary"],
    "bank_statement": result["bank_statement"],
}

evidence_references = result["evidence_references"]


# STEP 3: Run deterministic verification
findings = verify_application_fields(fields)


# STEP 4: Select the unattributed credit finding
finding = next(
    (
        item for item in findings
        if item.finding_type == "unattributed_credit"
    ),
    None,
)

if finding is None:
    raise ValueError(
        "No unattributed credit finding was generated."
    )


# STEP 5: Convert finding into a dictionary
finding_data = finding.model_dump()


# STEP 6: Retrieve only authorized evidence
retrieved_evidence = []

for evidence_id in finding_data["evidence_ids"]:

    evidence = retrieve_finding_evidence(
        evidence_id=evidence_id,
        finding=finding_data,
        evidence_references=evidence_references,
    )

    retrieved_evidence.append(evidence)


# STEP 7: Generate Gemini investigation report
report = generate_investigation_report(
    finding=finding_data,
    retrieved_evidence=retrieved_evidence,
)


# STEP 8: Display investigation report
print("\n========== NOIRTRACE INVESTIGATION ==========\n")

print(report.model_dump_json(indent=2))
