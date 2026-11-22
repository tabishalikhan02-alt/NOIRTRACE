
def create_base_case() -> dict:
    """Return a consistent synthetic application."""

    return {
        "application_id": "EV-001",
        "identity": {
            "full_name": "Ananya Sharma",
            "full_name_evidence_id": "E001",
        },
        "salary": {
            "employee_name": "Ananya Sharma",
            "employer_name": "Northstar Technologies",
            "net_monthly_salary": 45000,
            "employee_name_evidence_id": "E002",
            "net_monthly_salary_evidence_id": "E003",
        },
        "bank_statement": {
            "account_holder": "Ananya Sharma",
            "account_holder_evidence_id": "E004",
            "transactions": [
                {
                    "date": "05-09-2026",
                    "description": "Northstar Technologies",
                    "transaction_type": "credit",
                    "amount": 45000,
                    "evidence_id": "E005",
                }
            ],
        },
    }


def build_evaluation_inputs() -> dict[str, dict]:
    """Build independent inputs for each evaluation scenario."""

    cases = {}

    # EV-001: All information is consistent.
    cases["EV-001"] = create_base_case()

    # EV-002: Applicant names differ.
    data = create_base_case()
    data["salary"]["employee_name"] = "Ananya Verma"
    data["application_id"] = "EV-002"
    cases["EV-002"] = data

    # EV-003: Employer credit differs from declared salary.
    data = create_base_case()
    data["bank_statement"]["transactions"][0]["amount"] = 35000
    data["application_id"] = "EV-003"
    cases["EV-003"] = data

    # EV-004: An additional unattributed credit exists.
    data = create_base_case()
    data["bank_statement"]["transactions"].append({
        "date": "10-09-2026",
        "description": "UPI Transfer - R. Mehta",
        "transaction_type": "credit",
        "amount": 10000,
        "evidence_id": "E006",
    })
    data["application_id"] = "EV-004"
    cases["EV-004"] = data

    
    # EV-005: Employer names differ only in legal suffix formatting.
    data = create_base_case()
    data["salary"]["employer_name"] = "Northstar Technologies Pvt. Ltd."
    data["application_id"] = "EV-005"
    cases["EV-005"] = data

    # EV-006: Name capitalization and whitespace variation.
    data = create_base_case()
    data["identity"]["full_name"] = "  ananya   sharma  "
    data["application_id"] = "EV-006"
    cases["EV-006"] = data

    # EV-007: Applicant name missing from the salary slip.
    data = create_base_case()
    data["salary"]["employee_name"] = None
    data["application_id"] = "EV-007"
    cases["EV-007"] = data

    # EV-008: Similar but different employer name.
    data = create_base_case()
    data["salary"]["employer_name"] = "North Star Technologies"
    data["application_id"] = "EV-008"
    cases["EV-008"] = data

    # EV-009: Two employer credits total ₹45,000.
    data = create_base_case()
    data["bank_statement"]["transactions"] = [
        {
            "date": "05-09-2026",
            "description": "Northstar Technologies",
            "transaction_type": "credit",
            "amount": 20000,
            "evidence_id": "E005",
        },
        {
            "date": "15-09-2026",
            "description": "Northstar Technologies",
            "transaction_type": "credit",
            "amount": 25000,
            "evidence_id": "E006",
        },
    ]
    data["application_id"] = "EV-009"
    cases["EV-009"] = data

    # EV-010: Two employer credits total ₹40,000.
    data = create_base_case()
    data["bank_statement"]["transactions"] = [
        {
            "date": "05-09-2026",
            "description": "Northstar Technologies",
            "transaction_type": "credit",
            "amount": 20000,
            "evidence_id": "E005",
        },
        {
            "date": "15-09-2026",
            "description": "Northstar Technologies",
            "transaction_type": "credit",
            "amount": 20000,
            "evidence_id": "E006",
        },
    ]
    data["application_id"] = "EV-010"
    cases["EV-010"] = data


    # EV-011: Declared salary is missing.
    data = create_base_case()
    data["salary"]["net_monthly_salary"] = None
    data["application_id"] = "EV-011"
    cases["EV-011"] = data

    # EV-012: Bank statement has no transactions.
    data = create_base_case()
    data["bank_statement"]["transactions"] = []
    data["application_id"] = "EV-012"
    cases["EV-012"] = data

    # EV-013: Employer credit has a missing amount.
    data = create_base_case()
    data["bank_statement"]["transactions"][0]["amount"] = None
    data["application_id"] = "EV-013"
    cases["EV-013"] = data

    # EV-014: Employer credit has a non-numeric amount.
    data = create_base_case()
    data["bank_statement"]["transactions"][0]["amount"] = "unknown"
    data["application_id"] = "EV-014"
    cases["EV-014"] = data

    # EV-015: Employer credit has no evidence ID.
    data = create_base_case()
    data["bank_statement"]["transactions"][0]["amount"] = 35000
    del data["bank_statement"]["transactions"][0]["evidence_id"]
    data["application_id"] = "EV-015"
    cases["EV-015"] = data

    # EV-016: Identity document is missing the applicant's name.
    data = create_base_case()
    data["identity"]["full_name"] = None
    data["application_id"] = "EV-016"
    cases["EV-016"] = data

    # EV-017: Employer name is blank.
    data = create_base_case()
    data["salary"]["employer_name"] = ""
    data["application_id"] = "EV-017"
    cases["EV-017"] = data

    # EV-018: Employer transaction description is blank.
    data = create_base_case()
    data["bank_statement"]["transactions"][0]["description"] = ""
    data["application_id"] = "EV-018"
    cases["EV-018"] = data

    # EV-019: Employer transaction is classified as a debit.
    data = create_base_case()
    data["bank_statement"]["transactions"][0]["transaction_type"] = "debit"
    data["application_id"] = "EV-019"
    cases["EV-019"] = data

    # EV-020: Employer name differs in capitalization and whitespace.
    data = create_base_case()
    data["salary"]["employer_name"] = "  NORTHSTAR   TECHNOLOGIES  "
    data["application_id"] = "EV-020"
    cases["EV-020"] = data

    # EV-021: Bank account holder's name differs.
    data = create_base_case()
    data["bank_statement"]["account_holder"] = "Rahul Sharma"
    data["application_id"] = "EV-021"
    cases["EV-021"] = data

    # EV-022: An unrelated employer debit is ignored.
    data = create_base_case()
    data["bank_statement"]["transactions"].append({
        "date": "15-09-2026",
        "description": "Northstar Technologies",
        "transaction_type": "debit",
        "amount": 5000,
        "evidence_id": "E006",
    })
    data["application_id"] = "EV-022"
    cases["EV-022"] = data

    # EV-023: Employer credit is zero.
    data = create_base_case()
    data["bank_statement"]["transactions"][0]["amount"] = 0
    data["application_id"] = "EV-023"
    cases["EV-023"] = data

    # EV-024: Employer credit is a matching float value.
    data = create_base_case()
    data["bank_statement"]["transactions"][0]["amount"] = 45000.0
    data["application_id"] = "EV-024"
    cases["EV-024"] = data

    # EV-025: One of multiple employer credits has a missing amount.
    data = create_base_case()
    data["bank_statement"]["transactions"] = [
        {
            "date": "05-09-2026",
            "description": "Northstar Technologies",
            "transaction_type": "credit",
            "amount": 20000,
            "evidence_id": "E005",
        },
        {
            "date": "15-09-2026",
            "description": "Northstar Technologies",
            "transaction_type": "credit",
            "amount": None,
            "evidence_id": "E006",
        },
    ]
    data["application_id"] = "EV-025"
    cases["EV-025"] = data

    return cases

