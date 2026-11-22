
import requests

API_URL = "http://127.0.0.1:8000"


def get_application_findings(application_id: str):
    """Fetch verification findings for a loan application."""

    response = requests.get(
        f"{API_URL}/applications/{application_id}/findings",
        timeout=10,
    )

    response.raise_for_status()

    return response.json()


def submit_finding_review(
    application_id: str,
    finding_id: str,
    reviewer_id: str,
    action: str,
    reasoning: str,
):
    """Submit a human review decision to the NOIRTRACE API."""

    response = requests.post(
        f"{API_URL}/applications/{application_id}/findings/{finding_id}/review",
        json={
            "reviewer_id": reviewer_id,
            "action": action,
            "reasoning": reasoning,
        },
        timeout=10,
    )

    response.raise_for_status()

    return response.json()

def get_application_evidence(application_id: str):
    """Fetch extracted evidence references for an application."""

    response = requests.get(
        f"{API_URL}/applications/{application_id}/evidence",
        timeout=10,
    )

    response.raise_for_status()

    return response.json()

def get_application_investigations(application_id: str):
    response = requests.get(
        f"{API_URL}/applications/{application_id}/investigations",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def get_application_reviews(application_id: str):
    response = requests.get(
        f"{API_URL}/applications/{application_id}/reviews",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()
