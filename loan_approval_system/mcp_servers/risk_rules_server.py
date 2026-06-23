"""
RiskRules MCP Server
Provides financial risk analysis and calculations.
"""

import logging
from typing import Dict

logger = logging.getLogger(__name__)


def analyze_financial_risk(
    applicant_id: str,
    income: float,
    liabilities: float,
    loan_amount: float,
    credit_score: int,
) -> dict:
    """
    Analyze financial risk based on multiple factors.

    Args:
        applicant_id: Unique applicant identifier
        income: Annual income
        liabilities: Existing liabilities
        loan_amount: Requested loan amount
        credit_score: Credit score (300-850)

    Returns:
        Dictionary with risk analysis
    """
    logger.info(f"Analyzing financial risk for {applicant_id}")

    # Calculate Debt-to-Income (DTI) ratio
    monthly_income = income / 12
    estimated_monthly_loan_payment = calculate_monthly_payment(loan_amount, 5, 10)  # Assume 5% interest, 10 years
    monthly_liabilities = liabilities / 12  # Simplified

    total_debt = estimated_monthly_loan_payment + monthly_liabilities
    dti_ratio = total_debt / monthly_income if monthly_income > 0 else 1.0

    # Credit score risk level
    if credit_score >= 750:
        credit_risk_level = "low"
        credit_risk_score = 0.1
    elif credit_score >= 700:
        credit_risk_level = "medium"
        credit_risk_score = 0.4
    elif credit_score >= 650:
        credit_risk_level = "high"
        credit_risk_score = 0.6
    else:
        credit_risk_level = "very_high"
        credit_risk_score = 0.9

    # Loan amount risk
    loan_to_income_ratio = loan_amount / income
    if loan_to_income_ratio < 3:
        loan_risk = "low"
        loan_risk_score = 0.1
    elif loan_to_income_ratio < 5:
        loan_risk = "medium"
        loan_risk_score = 0.4
    else:
        loan_risk = "high"
        loan_risk_score = 0.7

    # DTI risk assessment
    if dti_ratio < 0.36:
        dti_risk = "low"
        dti_risk_score = 0.1
    elif dti_ratio < 0.50:
        dti_risk = "medium"
        dti_risk_score = 0.4
    else:
        dti_risk = "high"
        dti_risk_score = 0.7

    # Detect anomalies
    anomalies = []
    if dti_ratio > 0.60:
        anomalies.append("DTI ratio exceeds safe threshold (60%)")
    if loan_to_income_ratio > 6:
        anomalies.append("Loan amount exceeds 6x annual income")
    if credit_score < 620:
        anomalies.append("Credit score below standard lending threshold")

    # Calculate overall risk score (weighted average)
    overall_risk_score = (
        credit_risk_score * 0.4 + dti_risk_score * 0.4 + loan_risk_score * 0.2
    )
    overall_risk_score = min(1.0, max(0.0, overall_risk_score))

    reasoning = f"""
    Financial Risk Assessment Summary:
    - Debt-to-Income Ratio: {dti_ratio:.2f} ({dti_risk} risk)
    - Credit Score Risk: {credit_score} ({credit_risk_level})
    - Loan-to-Income Ratio: {loan_to_income_ratio:.2f}x ({loan_risk} risk)
    - Monthly Obligation: ${total_debt:,.2f}
    - Overall Risk Score: {overall_risk_score:.2f}
    """

    return {
        "success": True,
        "applicant_id": applicant_id,
        "debt_to_income_ratio": round(dti_ratio, 3),
        "credit_score_risk_level": credit_risk_level,
        "loan_amount_risk": loan_risk,
        "dti_risk_level": dti_risk,
        "anomaly_detected": len(anomalies) > 0,
        "anomalies": anomalies,
        "risk_score": round(overall_risk_score, 3),
        "monthly_payment": round(estimated_monthly_loan_payment, 2),
        "monthly_liabilities": round(monthly_liabilities, 2),
        "total_monthly_obligations": round(total_debt, 2),
        "reasoning": reasoning.strip(),
    }


def calculate_monthly_payment(principal: float, annual_rate: float, years: int) -> float:
    """
    Calculate monthly loan payment using standard mortgage formula.

    Args:
        principal: Loan amount
        annual_rate: Annual interest rate (as percentage)
        years: Loan term in years

    Returns:
        Monthly payment amount
    """
    monthly_rate = annual_rate / 100 / 12
    num_payments = years * 12

    if monthly_rate == 0:
        return principal / num_payments

    payment = principal * (
        (monthly_rate * (1 + monthly_rate) ** num_payments)
        / ((1 + monthly_rate) ** num_payments - 1)
    )
    return payment


def check_lending_rules(
    applicant_id: str,
    dti_ratio: float,
    credit_score: int,
    employment_risk: str,
) -> dict:
    """
    Check if applicant meets standard lending rules.

    Args:
        applicant_id: Unique applicant identifier
        dti_ratio: Debt-to-income ratio
        credit_score: Credit score
        employment_risk: Employment risk level (low/medium/high)

    Returns:
        Dictionary with rule check results
    """
    violations = []

    # Rule 1: Maximum DTI ratio
    if dti_ratio > 0.60:
        violations.append("Exceeds maximum DTI ratio of 60%")

    # Rule 2: Minimum credit score
    if credit_score < 620:
        violations.append("Below minimum credit score of 620")

    # Rule 3: Employment stability
    if employment_risk == "high":
        violations.append("High employment risk detected")

    compliant = len(violations) == 0

    return {
        "success": True,
        "applicant_id": applicant_id,
        "compliant": compliant,
        "violations": violations,
        "dti_ratio": round(dti_ratio, 3),
        "credit_score": credit_score,
    }


# MCP Tool definitions
MCP_TOOLS = [
    {
        "name": "analyze_financial_risk",
        "description": "Analyze financial risk based on income, liabilities, loan amount, and credit score",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                },
                "income": {
                    "type": "number",
                    "description": "Annual income in USD",
                },
                "liabilities": {
                    "type": "number",
                    "description": "Total existing liabilities in USD",
                },
                "loan_amount": {
                    "type": "number",
                    "description": "Requested loan amount in USD",
                },
                "credit_score": {
                    "type": "integer",
                    "description": "Credit score (300-850)",
                },
            },
            "required": ["applicant_id", "income", "liabilities", "loan_amount", "credit_score"],
        },
    },
    {
        "name": "check_lending_rules",
        "description": "Check if applicant meets standard lending compliance rules",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                },
                "dti_ratio": {
                    "type": "number",
                    "description": "Debt-to-income ratio",
                },
                "credit_score": {
                    "type": "integer",
                    "description": "Credit score",
                },
                "employment_risk": {
                    "type": "string",
                    "description": "Employment risk level (low/medium/high)",
                },
            },
            "required": ["applicant_id", "dti_ratio", "credit_score", "employment_risk"],
        },
    },
]


async def process_tool_call(tool_name: str, tool_input: dict) -> dict:
    """Process MCP tool calls."""
    if tool_name == "analyze_financial_risk":
        return analyze_financial_risk(
            tool_input.get("applicant_id", ""),
            tool_input.get("income", 0),
            tool_input.get("liabilities", 0),
            tool_input.get("loan_amount", 0),
            tool_input.get("credit_score", 0),
        )
    elif tool_name == "check_lending_rules":
        return check_lending_rules(
            tool_input.get("applicant_id", ""),
            tool_input.get("dti_ratio", 0),
            tool_input.get("credit_score", 0),
            tool_input.get("employment_risk", ""),
        )
    else:
        return {"success": False, "error": f"Unknown tool: {tool_name}"}
