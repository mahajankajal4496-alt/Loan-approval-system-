"""
LangGraph Orchestrator
Coordinates the workflow of multiple agents and manages state transitions.
"""

import logging
from typing import Dict, Any
import time
import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from orchestration.state import LoanApplicationState, validate_state, create_initial_state
from agents.applicant_agent import ApplicantProfileAgent
from agents.risk_agent import FinancialRiskAgent
from agents.decision_agent import LoanDecisionAgent
from agents.compliance_agent import ComplianceAgent

logger = logging.getLogger(__name__)


class LoanApplicationOrchestrator:
    """
    Orchestrates the multi-agent loan approval workflow using LangGraph patterns.
    Manages state transitions and agent execution sequence.
    """

    def __init__(self):
        """Initialize orchestrator with all agents."""
        self.applicant_agent = ApplicantProfileAgent()
        self.risk_agent = FinancialRiskAgent()
        self.decision_agent = LoanDecisionAgent()
        self.compliance_agent = ComplianceAgent()

        logger.info("Loan Application Orchestrator initialized")

    def process_application(
        self,
        applicant_id: str,
        loan_amount: float,
        loan_tenure: int,
        income: float,
        employment_type: str,
        credit_score: int,
        existing_liabilities: float = 0.0,
        location: str = "",
    ) -> Dict[str, Any]:
        """
        Process a complete loan application through the multi-agent workflow.

        Args:
            applicant_id: Unique applicant identifier
            loan_amount: Requested loan amount
            loan_tenure: Loan tenure in years
            income: Annual income
            employment_type: Type of employment
            credit_score: Credit score
            existing_liabilities: Existing liabilities
            location: Applicant location

        Returns:
            Final decision with all analysis
        """
        start_time = time.time()
        application_id = f"APP-{str(uuid.uuid4())[:8].upper()}"

        logger.info(f"Processing application {application_id} for {applicant_id}")

        # Step 1: Create and validate initial state
        state = create_initial_state(
            application_id=application_id,
            applicant_id=applicant_id,
            loan_amount=loan_amount,
            loan_tenure=loan_tenure,
            income=income,
            employment_type=employment_type,
            credit_score=credit_score,
            existing_liabilities=existing_liabilities,
            location=location,
        )

        is_valid, validation_errors = validate_state(state)
        if not is_valid:
            logger.error(f"Invalid application: {validation_errors}")
            state.errors.extend(validation_errors)
            return self._format_response(state, error=True)

        state.mark_stage_complete("validation")

        # Step 2: Applicant Profile Analysis
        logger.info(f"Stage 1/4: Analyzing applicant profile")
        applicant_result = self.applicant_agent.analyze(state)
        if not applicant_result.get("success"):
            logger.error(f"Applicant analysis failed: {applicant_result.get('error')}")
            state.add_error(applicant_result.get("error", "Unknown error"))
            return self._format_response(state, error=True)

        state.mark_stage_complete("profile_analysis")

        # Step 3: Financial Risk Analysis
        logger.info(f"Stage 2/4: Analyzing financial risk")
        risk_result = self.risk_agent.analyze(state)
        if not risk_result.get("success"):
            logger.error(f"Risk analysis failed: {risk_result.get('error')}")
            state.add_error(risk_result.get("error", "Unknown error"))
            return self._format_response(state, error=True)

        state.mark_stage_complete("risk_analysis")

        # Step 4: Loan Decision Making
        logger.info(f"Stage 3/4: Making loan decision")
        decision_result = self.decision_agent.analyze(state)
        if not decision_result.get("success"):
            logger.error(f"Decision synthesis failed: {decision_result.get('error')}")
            state.add_error(decision_result.get("error", "Unknown error"))
            return self._format_response(state, error=True)

        state.mark_stage_complete("decision")

        # Step 5: Compliance & Notification
        logger.info(f"Stage 4/4: Executing compliance actions")
        compliance_result = self.compliance_agent.analyze(state)
        if not compliance_result.get("success"):
            logger.error(f"Compliance processing failed: {compliance_result.get('error')}")
            state.add_error(compliance_result.get("error", "Unknown error"))
            return self._format_response(state, error=True)

        state.mark_stage_complete("compliance")

        # Calculate processing time
        state.processing_time_seconds = time.time() - start_time

        logger.info(
            f"Application {application_id} processed successfully in {state.processing_time_seconds:.2f}s"
        )

        return self._format_response(state, error=False)

    def _format_response(self, state: LoanApplicationState, error: bool = False) -> Dict[str, Any]:
        """
        Format orchestrator response from workflow state.

        Args:
            state: Final workflow state
            error: Whether an error occurred

        Returns:
            Formatted response dictionary
        """
        response = {
            "success": not error,
            "application_id": state.application_id,
            "applicant_id": state.applicant_id,
            "decision": state.final_decision.upper() if state.final_decision != "pending" else "PENDING",
            "risk_score": round(state.overall_risk_score, 3),
            "confidence_level": state.decision_confidence,
            "case_id": state.case_id,
            "processing_time_seconds": state.processing_time_seconds,
        }

        if state.applicant_profile:
            response["applicant_profile"] = state.applicant_profile

        if state.risk_analysis:
            response["risk_analysis"] = state.risk_analysis

        if state.decision_explanation:
            response["decision_explanation"] = state.decision_explanation

        if state.decision_factors:
            response["key_factors"] = state.decision_factors

        if state.recommendation:
            response["recommendation"] = state.recommendation

        if state.errors:
            response["errors"] = state.errors

        return response

    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about all agents in the system."""
        return {
            "agents": [
                self.applicant_agent.get_agent_info(),
                self.risk_agent.get_agent_info(),
                self.decision_agent.get_agent_info(),
                self.compliance_agent.get_agent_info(),
            ],
            "workflow_stages": [
                "validation",
                "profile_analysis",
                "risk_analysis",
                "decision",
                "compliance",
            ],
        }
