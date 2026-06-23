"""
Compliance & Action Orchestrator Agent
Handles logging, notifications, and compliance tracking.
"""

import logging
from typing import Dict, Any
import sys
import os
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent
from orchestration.state import LoanApplicationState
from config import COMPLIANCE_AGENT_PROMPT
from mcp_servers import notification_server

logger = logging.getLogger(__name__)


class ComplianceAgent(BaseAgent):
    """
    Agent responsible for compliance, notification, and audit trail management
    using the NotificationSystem MCP server.
    """

    def __init__(self):
        """Initialize Compliance Agent."""
        super().__init__(
            agent_name="Compliance & Action Orchestrator",
            system_prompt=COMPLIANCE_AGENT_PROMPT,
            mcp_tools=notification_server.MCP_TOOLS,
        )

    def analyze(self, state: LoanApplicationState) -> Dict[str, Any]:
        """
        Execute compliance actions, logging, and notifications.

        Args:
            state: Current workflow state with final decision

        Returns:
            Compliance action results
        """
        logger.info(f"Executing compliance actions for {state.applicant_id}")

        try:
            # Generate case ID if not already set
            if not state.case_id:
                state.case_id = f"CASE-{str(uuid.uuid4())[:8].upper()}"

            # Create case record
            case_result = notification_server.create_case_record(
                applicant_id=state.applicant_id,
                decision=state.final_decision.upper(),
                application_data={
                    "loan_amount": state.loan_amount,
                    "income": state.income,
                    "credit_score": state.credit_score,
                    "employment_type": state.employment_type,
                },
            )

            if case_result.get("success"):
                state.case_id = case_result.get("case_id", state.case_id)

            # Log decision to audit trail
            log_result = notification_server.log_decision(
                applicant_id=state.applicant_id,
                case_id=state.case_id,
                decision=state.final_decision.upper(),
                risk_score=state.overall_risk_score,
                confidence_level=state.decision_confidence,
                key_factors=state.decision_factors,
                explanation=state.decision_explanation,
            )

            if log_result.get("success"):
                state.decision_logged = True
                state.audit_id = log_result.get("audit_id", "")

            # Send notification
            notification_result = notification_server.send_notification(
                applicant_id=state.applicant_id,
                decision=state.final_decision.upper(),
                case_id=state.case_id,
                email=None,  # In production, would get from database
                phone=None,   # In production, would get from database
            )

            if notification_result.get("success"):
                state.notification_sent = notification_result.get("notification_sent", False)

            logger.info(f"Compliance actions complete for case {state.case_id}")

            return {
                "success": True,
                "case_id": state.case_id,
                "audit_id": state.audit_id,
                "notification_sent": state.notification_sent,
                "decision_logged": state.decision_logged,
            }

        except Exception as e:
            logger.error(f"Error in compliance processing: {str(e)}")
            return {"success": False, "error": str(e)}

    def generate_compliance_summary(self, state: LoanApplicationState) -> str:
        """
        Generate compliance and action summary.

        Args:
            state: Final application state

        Returns:
            Formatted compliance summary
        """
        summary = f"""
        COMPLIANCE & ACTION SUMMARY
        ============================

        Case ID: {state.case_id}
        Applicant ID: {state.applicant_id}
        Application ID: {state.application_id}

        Decision: {state.final_decision.upper()}
        Decision Logged: {'✓' if state.decision_logged else '✗'}
        Audit ID: {state.audit_id if state.audit_id else 'N/A'}

        Notification Status: {'✓ Sent' if state.notification_sent else '✗ Pending'}

        Decision Details:
        - Risk Score: {state.overall_risk_score:.1%}
        - Confidence: {state.decision_confidence}%

        Audit Trail: Available for compliance review
        """
        return summary.strip()

    def get_audit_trail(self, applicant_id: str = None, case_id: str = None) -> Dict[str, Any]:
        """
        Retrieve audit trail for compliance verification.

        Args:
            applicant_id: Optional filter by applicant
            case_id: Optional filter by case

        Returns:
            Audit trail records
        """
        return notification_server.get_audit_trail(
            applicant_id=applicant_id,
            case_id=case_id,
        )
