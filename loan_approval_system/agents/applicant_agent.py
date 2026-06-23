"""
Applicant Profile Agent
Analyzes applicant profile, employment, and credit history.
"""

import logging
from typing import Dict, Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent
from orchestration.state import LoanApplicationState
from config import APPLICANT_AGENT_PROMPT
from mcp_servers import applicant_db_server

logger = logging.getLogger(__name__)


class ApplicantProfileAgent(BaseAgent):
    """
    Agent responsible for analyzing applicant profile, employment stability,
    and credit history using the ApplicantDB MCP server.
    """

    def __init__(self):
        """Initialize Applicant Profile Agent."""
        super().__init__(
            agent_name="Applicant Profile Agent",
            system_prompt=APPLICANT_AGENT_PROMPT,
            mcp_tools=applicant_db_server.MCP_TOOLS,
        )

    def analyze(self, state: LoanApplicationState) -> Dict[str, Any]:
        """
        Analyze applicant profile and employment.

        Args:
            state: Current workflow state

        Returns:
            Updated state with applicant analysis
        """
        logger.info(f"Analyzing applicant profile for {state.applicant_id}")

        try:
            # Get applicant profile from mock database
            profile_result = applicant_db_server.get_applicant_profile(state.applicant_id)

            if not profile_result.get("success"):
                logger.warning(f"Could not fetch applicant profile: {profile_result.get('error')}")
                return {
                    "success": False,
                    "error": profile_result.get("error"),
                }

            # Extract profile data
            profile = profile_result
            state.applicant_profile = profile
            state.income_stability_score = profile.get("income_stability_score", 0)
            state.employment_risk = profile.get("employment_risk", "medium")
            state.credit_history_summary = profile.get("credit_history_summary", "")
            state.payment_history = profile.get("payment_history", "")

            # Get additional details
            credit_history = applicant_db_server.get_credit_score_history(state.applicant_id)
            employment_verification = applicant_db_server.get_employment_verification(
                state.applicant_id
            )

            logger.info(f"Applicant analysis complete: {state.applicant_id}")

            return {
                "success": True,
                "profile": profile,
                "credit_history": credit_history.get("history", []),
                "credit_trend": credit_history.get("trend", ""),
                "employment_verified": employment_verification.get("verification_status") == "verified",
                "years_employed": employment_verification.get("years_employed", 0),
            }

        except Exception as e:
            logger.error(f"Error in applicant analysis: {str(e)}")
            return {"success": False, "error": str(e)}

    def generate_analysis_summary(self, profile_data: dict) -> str:
        """
        Generate human-readable summary of applicant analysis.

        Args:
            profile_data: Profile data from analysis

        Returns:
            Formatted summary
        """
        summary = f"""
        APPLICANT PROFILE ANALYSIS
        ==========================

        Name: {profile_data.get('name', 'Unknown')}
        Age: {profile_data.get('age', 'Unknown')}
        Employment Type: {profile_data.get('employment_type', 'Unknown')}
        Years in Current Employment: {profile_data.get('years_in_current_employment', 0)}

        Income Stability Score: {profile_data.get('income_stability_score', 0)}/100
        Employment Risk: {profile_data.get('employment_risk', 'Unknown')}

        Credit History Summary:
        {profile_data.get('credit_history_summary', 'No data available')}

        Payment History: {profile_data.get('payment_history', 'No data available')}

        Application Completeness: {profile_data.get('application_completeness', 0)}%
        """
        return summary.strip()
