
import json

from app.document_extractor import extract_application_fields
from app.verification_engine import verify_application_fields
from app.evidence_tools import retrieve_finding_evidence
from app.investigation_llm import generate_investigation_report


def run_ev_l01():

    # Step 1: Extract the synthetic application data.
    extracted = extract_application_fields("APP-001")

    # Step 2: Generate deterministic findings.
    findings = verify_application_fields(extracted)

    # Step 3: Select the unattributed credit finding.
    finding = next(
        item
        for item in findings
        if item.finding_type == "unattributed_credit"
    )

    finding_data = finding.model_dump(mode="json")

    # Step 4: Retrieve only the evidence associated with this finding.
    retrieved_evidence = [
        retrieve_finding_evidence(
            evidence_id=evidence_id,
            finding=finding_data,
            evidence_references=[
                evidence.model_dump(mode="json")
                for evidence in extracted["evidence_references"]
            ],
        )
        for evidence_id in finding_data["evidence_ids"]
    ]

    # Step 5: Generate the actual Gemini investigation report.
    report = generate_investigation_report(
        finding=finding_data,
        retrieved_evidence=retrieved_evidence,
    )

    # Step 6: Display the structured report.
    print("\n===== EV-L01 INVESTIGATION REPORT =====")

    print(
        json.dumps(
            report.model_dump(mode="json"),
            indent=4,
            ensure_ascii=False,
        )
    )

    return report


def run_ev_l02():
    extracted = extract_application_fields("APP-001")
    findings = verify_application_fields(extracted)

    finding = next(
        item for item in findings
        if item.finding_type == "salary_credit_mismatch"
    )

    finding_data = finding.model_dump(mode="json")

    evidence_references = [
        evidence.model_dump(mode="json")
        for evidence in extracted["evidence_references"]
    ]

    retrieved_evidence = [
        retrieve_finding_evidence(
            evidence_id=evidence_id,
            finding=finding_data,
            evidence_references=evidence_references,
        )
        for evidence_id in finding_data["evidence_ids"]
    ]

    report = generate_investigation_report(
        finding=finding_data,
        retrieved_evidence=retrieved_evidence,
    )

    print("\nEV-L02: Salary Credit Mismatch")
    print(report.model_dump_json(indent=2))

    return report


def run_ev_l03():
    finding = {
        "finding_id": "EV-L03-F001",
        "application_id": "EV-L03",
        "finding_type": "identity_name_mismatch",
        "severity": "medium",
        "description": (
            "The name recorded on the identity document "
            "does not match the employee name recorded "
            "on the salary slip."
        ),
        "evidence_ids": [
            "EV-L03-E003",
            "EV-L03-E004",
        ],
    }

    evidence_references = [
        {
            "evidence_id": "EV-L03-E003",
            "document_id": "EV-L03-DOC-001",
            "field_name": "full_name",
            "value": "Ananya Sharma",
            "source_text": "Full Name: Ananya Sharma",
        },
        {
            "evidence_id": "EV-L03-E004",
            "document_id": "EV-L03-DOC-002",
            "field_name": "employee_name",
            "value": "Ananya Verma",
            "source_text": "Employee Name: Ananya Verma",
        },
    ]

    retrieved_evidence = [
        retrieve_finding_evidence(
            evidence_id=evidence_id,
            finding=finding,
            evidence_references=evidence_references,
        )
        for evidence_id in finding["evidence_ids"]
    ]

    report = generate_investigation_report(
        finding=finding,
        retrieved_evidence=retrieved_evidence,
    )

    print("\nEV-L03: Identity Inconsistency")
    print(report.model_dump_json(indent=2))

    return report


def run_ev_l04():
    finding = {
        "finding_id": "EV-L04-F001",
        "application_id": "EV-L04",
        "finding_type": "salary_credit_comparison",
        "severity": "low",
        "description": (
            "Compare the declared net monthly salary "
            "with the total employer credits recorded "
            "for the corresponding payment period."
        ),
        "evidence_ids": [
            "EV-L04-E001",
            "EV-L04-E002",
            "EV-L04-E003",
            "EV-L04-E004",
        ],
    }

    
    evidence_references = [
        {
            "evidence_id": "EV-L04-E001",
            "document_id": "EV-L04-DOC-002",
            "field_name": "net_monthly_salary",
            "value": 45000,
            "source_text": (
                "Employee: Ananya Sharma | "
                "Employer: Northstar Technologies | "
                "Salary Month: September 2026 | "
                "Net Monthly Salary: ₹45,000"
            ),
        },
        {
            "evidence_id": "EV-L04-E002",
            "document_id": "EV-L04-DOC-003",
            "field_name": "employer_salary_credit",
            "value": 45000,
            "source_text": (
                "05-09-2026 | Northstar Technologies "
                "| Credit | ₹45,000"
            ),
        },
        {
            "evidence_id": "EV-L04-E003",
            "document_id": "EV-L04-DOC-003",
            "field_name": "statement_period",
            "value": "September 2026",
            "source_text": (
                "Bank Statement Period: "
                "01-09-2026 to 30-09-2026"
            ),
        },
        {
            "evidence_id": "EV-L04-E004",
            "document_id": "EV-L04-DOC-003",
            "field_name": "total_employer_credits",
            "value": 45000,
            "source_text": (
                "Total credits from Northstar Technologies "
                "during September 2026: ₹45,000. "
                "No other Northstar Technologies credits "
                "are recorded in this statement."
            ),
        },
    ]


    retrieved_evidence = [
        retrieve_finding_evidence(
            evidence_id=evidence_id,
            finding=finding,
            evidence_references=evidence_references,
        )
        for evidence_id in finding["evidence_ids"]
    ]

    report = generate_investigation_report(
        finding=finding,
        retrieved_evidence=retrieved_evidence,
    )

    print("\nEV-L04: Consistent Financial Records")
    print(report.model_dump_json(indent=2))

    return report


if __name__ == "__main__":
    run_ev_l04()