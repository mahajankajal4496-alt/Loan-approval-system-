"""
Financial Risk Analysis Agent
Analyzes financial risk, DTI ratios, and anomalies.
"""

import logging
from typing import Dict, Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent
from orchestration.state import LoanApplicationState
from config import RISK_AGENT_PROMPT
from mcp_servers import risk_rules_server

logger = logging.getLogger(__name__)


class FinancialRiskAgent(BaseAgent):
    """
    Agent responsible for financial risk analysis using the RiskRules MCP server.
    Calculates DTI ratios, assesses credit risk, and detects anomalies.
    """

    def __init__(self):
        """Initialize Financial Risk Agent."""
        super().__init__(
            agent_name="Financial Risk Agent",
            system_prompt=RISK_AGENT_PROMPT,
            mcp_tools=risk_rules_server.MCP_TOOLS,
        )

    def analyze(self, state: LoanApplicationState) -> Dict[str, Any]:
        """
        Analyze financial risk for applicant.

        Args:
            state: Current workflow state with applicant financial data

        Returns:
            Updated state with risk analysis
        """
        logger.info(f"Analyzing financial risk for {state.applicant_id}")

        try:
            # Analyze financial risk
            risk_result = risk_rules_server.analyze_financial_risk(
                applicant_id=state.applicant_id,
                income=state.income,
                liabilities=state.existing_liabilities,
                loan_amount=state.loan_amount,
                credit_score=state.credit_score,
            )

            if not risk_result.get("success"):
                logger.warning(f"Could not analyze financial risk: {risk_result.get('error')}")
                return {
                    "success": False,
                    "error": risk_result.get("error"),
                }

            # Extract risk analysis data
            state.risk_analysis = risk_result
            state.debt_to_income_ratio = risk_result.get("debt_to_income_ratio", 0)
            state.credit_score_risk_level = risk_result.get("credit_score_risk_level", "medium")
            state.loan_amount_risk = risk_result.get("loan_amount_risk", "medium")
            state.anomaly_detected = risk_result.get("anomaly_detected", False)
            state.anomalies = risk_result.get("anomalies", [])
            state.financial_risk_score = risk_result.get("risk_score", 0.5)

            # Check lending rules compliance
            rules_check = risk_rules_server.check_lending_rules(
                applicant_id=state.applicant_id,
                dti_ratio=state.debt_to_income_ratio,
                credit_score=state.credit_score,
                employment_risk=state.employment_risk,
            )

            logger.info(f"Financial risk analysis complete: {state.applicant_id}")

            return {
                "success": True,
                "risk_analysis": risk_result,
                "rules_compliant": rules_check.get("compliant", False),
                "rule_violations": rules_check.get("violations", []),
            }

        except Exception as e:
            logger.error(f"Error in risk analysis: {str(e)}")
            return {"success": False, "error": str(e)}

    def generate_risk_report(self, risk_data: dict) -> str:
        """
        Generate detailed risk assessment report.

        Args:
            risk_data: Risk analysis data

        Returns:
            Formatted risk report
        """
        report = f"""
        FINANCIAL RISK ASSESSMENT REPORT
        ================================

        Risk Metrics:
        - Overall Risk Score: {risk_data.get('risk_score', 0):.2%} (0% = low, 100% = high)
        - Debt-to-Income Ratio: {risk_data.get('debt_to_income_ratio', 0):.2%}
        - Credit Score Risk Level: {risk_data.get('credit_score_risk_level', 'Unknown')}
        - Loan-to-Income Risk: {risk_data.get('loan_amount_risk', 'Unknown')}

        Monthly Obligations:
        - Estimated Loan Payment: ${risk_data.get('monthly_payment', 0):,.2f}
        - Existing Liabilities: ${risk_data.get('monthly_liabilities', 0):,.2f}
        - Total Monthly Obligations: ${risk_data.get('total_monthly_obligations', 0):,.2f}

        Analysis:
        {risk_data.get('reasoning', 'No reasoning available')}
        """

        if risk_data.get("anomalies"):
            report += f"\n\nAnomalies Detected:\n"
            for anomaly in risk_data.get("anomalies", []):
                report += f"  - {anomaly}\n"

        return report.strip()
