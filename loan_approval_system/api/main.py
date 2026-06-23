"""
FastAPI Gateway Server
REST API for loan application submission and status retrieval.
"""

import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.schemas import (
    LoanApplication,
    LoanApplicationResponse,
    HealthCheckResponse,
    DecisionType,
)
from orchestration.orchestrator import LoanApplicationOrchestrator
from config import API_HOST, API_PORT, DECISION_APPROVE_THRESHOLD, DECISION_REJECT_THRESHOLD

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Loan Approval System API",
    description="Multi-Agent AI system for loan application processing",
    version="1.0.0",
)

# Add CORS middleware to allow Streamlit connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = LoanApplicationOrchestrator()

# Application store (in production, use a database)
application_store = {}


@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """
    Health check endpoint to verify API is running.

    Returns:
        Health status with timestamp
    """
    logger.info("Health check requested")
    return HealthCheckResponse(
        status="healthy",
        services={
            "orchestrator": "operational",
            "applicant_agent": "operational",
            "risk_agent": "operational",
            "decision_agent": "operational",
            "compliance_agent": "operational",
        },
    )


@app.post("/api/submit-application", response_model=LoanApplicationResponse)
async def submit_application(application: LoanApplication):
    """
    Submit a loan application for processing.

    Args:
        application: Loan application data

    Returns:
        Application response with decision and analysis

    Raises:
        HTTPException: If processing fails
    """
    logger.info(f"Received loan application for {application.applicant_id}")

    try:
        # Process application through orchestrator
        result = orchestrator.process_application(
            applicant_id=application.applicant_id,
            loan_amount=application.loan_amount,
            loan_tenure=application.loan_tenure,
            income=application.income,
            employment_type=application.employment_type.value,
            credit_score=application.credit_score,
            existing_liabilities=application.existing_liabilities,
            location=application.location,
        )

        if not result.get("success"):
            error_msg = result.get("errors", ["Processing failed"])
            logger.error(f"Application processing failed: {error_msg}")
            raise HTTPException(status_code=400, detail=f"Processing failed: {error_msg}")

        # Map decision string to DecisionType enum
        decision_str = result.get("decision", "REVIEW").lower()
        if decision_str == "approve":
            decision = DecisionType.APPROVE
        elif decision_str == "reject":
            decision = DecisionType.REJECT
        else:
            decision = DecisionType.REVIEW

        # Build response
        response = LoanApplicationResponse(
            application_id=result.get("application_id", ""),
            applicant_id=result.get("applicant_id", ""),
            decision=decision,
            risk_score=result.get("risk_score", 0.5),
            confidence_level=result.get("confidence_level", 50),
            applicant_profile=result.get("applicant_profile"),
            risk_analysis=result.get("risk_analysis"),
            explanation=result.get("decision_explanation", ""),
            key_factors=result.get("key_factors", []),
            processing_time_seconds=result.get("processing_time_seconds", 0),
        )

        # Store application for later retrieval
        application_store[response.application_id] = response

        logger.info(f"Application {response.application_id} processed successfully")
        return response

    except Exception as e:
        logger.error(f"Error processing application: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/api/application-status/{application_id}", response_model=LoanApplicationResponse)
async def get_application_status(application_id: str):
    """
    Retrieve the status and decision for a previously submitted application.

    Args:
        application_id: Application ID to retrieve

    Returns:
        Application response with current status

    Raises:
        HTTPException: If application not found
    """
    logger.info(f"Status check for application {application_id}")

    if application_id not in application_store:
        logger.warning(f"Application {application_id} not found")
        raise HTTPException(status_code=404, detail=f"Application {application_id} not found")

    return application_store[application_id]


@app.get("/api/agents/info")
async def get_agents_info():
    """
    Get information about available agents in the system.

    Returns:
        Agent configuration and capabilities
    """
    logger.info("Agents information requested")
    return orchestrator.get_agent_info()


@app.get("/api/stats")
async def get_stats():
    """
    Get system statistics and processing metrics.

    Returns:
        System statistics
    """
    logger.info("Statistics requested")

    if not application_store:
        return {
            "total_applications": 0,
            "approved": 0,
            "rejected": 0,
            "under_review": 0,
            "average_processing_time": 0,
        }

    applications = list(application_store.values())
    approved = sum(1 for app in applications if app.decision == DecisionType.APPROVE)
    rejected = sum(1 for app in applications if app.decision == DecisionType.REJECT)
    under_review = sum(1 for app in applications if app.decision == DecisionType.REVIEW)
    avg_time = (
        sum(app.processing_time_seconds for app in applications) / len(applications)
        if applications
        else 0
    )

    return {
        "total_applications": len(applications),
        "approved": approved,
        "rejected": rejected,
        "under_review": under_review,
        "average_processing_time": round(avg_time, 2),
        "approval_rate": round((approved / len(applications)) * 100, 1) if applications else 0,
    }


@app.on_event("startup")
async def startup_event():
    """Initialize on API startup."""
    logger.info("Loan Approval API starting up")
    logger.info(f"API running on {API_HOST}:{API_PORT}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on API shutdown."""
    logger.info("Loan Approval API shutting down")


if __name__ == "__main__":
    import uvicorn

    logger.info(f"Starting FastAPI server on {API_HOST}:{API_PORT}")
    uvicorn.run(
        app,
        host=API_HOST,
        port=API_PORT,
        log_level="info",
    )
