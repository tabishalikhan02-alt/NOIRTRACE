from app.application_service import process_application
from app.api_models import ApplicationProcessingResponse
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException

from app.database import DATABASE_PATH
from app.finding_repository import FindingRepository
from app.api_models import FindingsResponse, InvestigationResultsResponse

from app.api_models import ReviewRequest, ReviewResponse
from app.review_repository import ReviewRepository
from app.review_service import record_review_decision
from app.review_service import get_finding_review_status

from app.api_models import ReviewHistoryResponse

from app.document_extractor import extract_application_fields
from app.models import EvidenceReference
from app.investigation_repository import InvestigationRepository
from app.database import DATABASE_PATH, initialize_database

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="NOIRTRACE API",
    description="Evidence-driven financial document investigation system.",
    version="0.1.0",
    lifespan=lifespan,
)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "NOIRTRACE",
    }



@app.post(
    "/applications/{application_id}/process",
    response_model=ApplicationProcessingResponse,
)
def process_application_endpoint(application_id: str):
    """
    Process a loan application through the
    NOIRTRACE verification and investigation pipeline.
    """

    try:
        result = process_application(application_id)
        return result

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        # Log the actual error on the server.
        print(f"Unexpected processing error: {error}")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while processing the application.",
        ) from error

@app.get(
    "/applications/{application_id}/findings",
    response_model=FindingsResponse,
)
def get_application_findings(application_id: str):
    """Retrieve findings with their current human review status."""

    finding_repository = FindingRepository(str(DATABASE_PATH))
    review_repository = ReviewRepository(str(DATABASE_PATH))

    findings = finding_repository.get_findings(application_id)

    if not findings:
        raise HTTPException(
            status_code=404,
            detail=f"No findings found for application: {application_id}",
        )

    findings_with_status = []

    for finding in findings:
        review_status = get_finding_review_status(
            repository=review_repository,
            application_id=application_id,
            finding_id=finding.finding_id,
        )

        finding_data = finding.model_dump()
        finding_data["review_status"] = review_status

        findings_with_status.append(finding_data)

    return {
        "application_id": application_id,
        "findings": findings_with_status,
    }


@app.get(
    "/applications/{application_id}/evidence",
    response_model=list[EvidenceReference],
)
def get_application_evidence(application_id: str):

    try:
        extracted = extract_application_fields(application_id)

        return extracted["evidence_references"]

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

@app.get(
    "/applications/{application_id}/investigations",
    response_model=InvestigationResultsResponse,
)
def get_application_investigations(application_id: str):
    repository = InvestigationRepository(str(DATABASE_PATH))

    investigations = repository.get_results(application_id)

    return {
        "application_id": application_id,
        "investigations": investigations,
    }

@app.post(
    "/applications/{application_id}/findings/{finding_id}/review",
    response_model=ReviewResponse,
)
def submit_finding_review(
    application_id: str,
    finding_id: str,
    request: ReviewRequest,
):
    """Submit and persist a human review decision."""

    finding_repository = FindingRepository(str(DATABASE_PATH))
    review_repository = ReviewRepository(str(DATABASE_PATH))

    findings = finding_repository.get_findings(application_id)

    if not findings:
        raise HTTPException(
            status_code=404,
            detail=f"No findings found for application: {application_id}",
        )

    try:
        decision = record_review_decision(
            repository=review_repository,
            application_id=application_id,
            finding_id=finding_id,
            reviewer_id=request.reviewer_id,
            action=request.action,
            reasoning=request.reasoning,
            findings=findings,
        )

        return {"decision": decision}

    except LookupError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    except PermissionError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error


@app.get(
    "/applications/{application_id}/reviews",
    response_model=ReviewHistoryResponse,
)
def get_application_reviews(application_id: str):
    """Retrieve human review history for an application."""

    repository = ReviewRepository(str(DATABASE_PATH))

    reviews = repository.get_review_history(application_id)

    if not reviews:
        raise HTTPException(
            status_code=404,
            detail=f"No review history found for application: {application_id}",
        )

    return {
        "application_id": application_id,
        "reviews": reviews,
    }
