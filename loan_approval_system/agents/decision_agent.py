"""
Loan Decision Agent
Synthesizes all analysis into final approval decision.
"""

import logging
from typing import Dict, Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent
from orchestration.state import LoanApplicationState
from config import DECISION_AGENT_PROMPT
from mcp_servers import decision_synthesis_server

logger = logging.getLogger(__name__)


class LoanDecisionAgent(BaseAgent):
    """
    Agent responsible for synthesizing all analysis and making the final
    loan decision using the DecisionSynthesis MCP server.
    """

    def __init__(self):
        """Initialize Loan Decision Agent."""
        super().__init__(
            agent_name="Loan Decision Agent",
            system_prompt=DECISION_AGENT_PROMPT,
            mcp_tools=decision_synthesis_server.MCP_TOOLS,
        )

    def analyze(self, state: LoanApplicationState) -> Dict[str, Any]:
        """
        Synthesize all analysis and make final decision.

        Args:
            state: Current workflow state with all analysis results

        Returns:
            Final decision with confidence and explanation
        """
        logger.info(f"Making loan decision for {state.applicant_id}")

        try:
            # Validate we have required analysis
            if not state.applicant_profile or not state.risk_analysis:
                logger.error("Missing required analysis data for decision")
                return {
                    "success": False,
                    "error": "Missing applicant profile or risk analysis",
                }

            # Use decision synthesis to make final decision
            decision_result = decision_synthesis_server.synthesize_decision(
                applicant_id=state.applicant_id,
                income_stability_score=state.income_stability_score,
                employment_risk=state.employment_risk,
                dti_ratio=state.debt_to_income_ratio,
                credit_score=state.credit_score,
                risk_score=state.financial_risk_score,
                anomaly_detected=state.anomaly_detected,
            )

            if not decision_result.get("success"):
                logger.warning(f"Could not synthesize decision: {decision_result.get('error')}")
                return {
                    "success": False,
                    "error": decision_result.get("error"),
                }

            # Extract decision data
            state.final_decision = decision_result.get("decision", "review").lower()
            state.decision_confidence = decision_result.get("confidence_level", 50)
            state.overall_risk_score = decision_result.get("risk_score", 0.5)
            state.decision_factors = decision_result.get("key_factors", [])
            state.decision_explanation = decision_result.get("explanation", "")
            state.recommendation = decision_result.get("recommendation", "")

            logger.info(
                f"Decision made: {state.final_decision.upper()} "
                f"(Confidence: {state.decision_confidence}%)"
            )

            return {
                "success": True,
                "decision": decision_result.get("decision"),
                "confidence": decision_result.get("confidence_level"),
                "factors": decision_result.get("key_factors"),
                "explanation": decision_result.get("explanation"),
                "recommendation": decision_result.get("recommendation"),
            }

        except Exception as e:
            logger.error(f"Error in decision synthesis: {str(e)}")
            return {"success": False, "error": str(e)}

    def generate_decision_summary(self, state: LoanApplicationState) -> str:
        """
        Generate formatted decision summary.

        Args:
            state: Final application state with decision

        Returns:
            Formatted decision summary
        """
        summary = f"""
        LOAN DECISION SUMMARY
        ====================

        Application ID: {state.application_id}
        Applicant ID: {state.applicant_id}
        Decision: {state.final_decision.upper()}
        Confidence Level: {state.decision_confidence}%
        Overall Risk Score: {state.overall_risk_score:.1%}

        Key Decision Factors:
        """
        for i, factor in enumerate(state.decision_factors, 1):
            summary += f"\n        {i}. {factor}"

        summary += f"\n\nExplanation:\n        {state.decision_explanation}\n"

        if state.recommendation:
            summary += f"\nRecommendation:\n        {state.recommendation}\n"

        return summary.strip()
