"""
DecisionSynthesis MCP Server
Synthesizes all analysis into final loan decision.
"""

import logging
from typing import Dict

logger = logging.getLogger(__name__)


def synthesize_decision(
    applicant_id: str,
    income_stability_score: float,
    employment_risk: str,
    dti_ratio: float,
    credit_score: int,
    risk_score: float,
    anomaly_detected: bool,
) -> dict:
    """
    Synthesize all factors into a final loan decision.

    Args:
        applicant_id: Unique applicant identifier
        income_stability_score: Income stability score (0-100)
        employment_risk: Employment risk level (low/medium/high)
        dti_ratio: Debt-to-income ratio
        credit_score: Credit score (300-850)
        risk_score: Overall risk score (0-1)
        anomaly_detected: Whether anomalies were detected

    Returns:
        Dictionary with decision and explanation
    """
    logger.info(f"Synthesizing decision for {applicant_id}")

    # Decision logic based on risk score and other factors
    decision_factors = []
    confidence_score = 50

    # Rule 1: Check absolute thresholds
    if risk_score < 0.3:
        decision = "approve"
        confidence_score = 85
        decision_factors.append("Low overall risk score")
    elif risk_score > 0.7:
        decision = "reject"
        confidence_score = 80
        decision_factors.append("High overall risk score exceeds threshold")
    else:
        # Middle ground - need closer analysis
        decision = "review"
        confidence_score = 60
        decision_factors.append("Risk score in borderline range - manual review recommended")

    # Add influencing factors
    if income_stability_score >= 80:
        decision_factors.append("Strong income stability")
        if decision != "reject":
            confidence_score += 5
    elif income_stability_score < 50:
        decision_factors.append("Weak income stability increases risk")
        if decision == "approve":
            decision = "review"
            confidence_score -= 15

    if employment_risk == "low":
        decision_factors.append("Low employment risk is favorable")
        if decision != "reject":
            confidence_score += 5
    elif employment_risk == "high":
        decision_factors.append("High employment risk")
        if decision == "approve":
            decision = "review"
            confidence_score -= 10

    if dti_ratio > 0.50:
        decision_factors.append(f"DTI ratio of {dti_ratio:.2f} is concerning")
        if decision == "approve":
            decision = "review"
    elif dti_ratio < 0.36:
        decision_factors.append(f"Healthy DTI ratio of {dti_ratio:.2f}")
        if decision != "reject":
            confidence_score += 5

    if credit_score >= 750:
        decision_factors.append("Excellent credit score")
        if decision != "reject":
            confidence_score += 5
    elif credit_score < 650:
        decision_factors.append("Credit score below standard threshold")
        if decision == "approve":
            decision = "review"
            confidence_score -= 15

    if anomaly_detected:
        decision_factors.append("Anomalies detected in application")
        if decision == "approve":
            decision = "review"
            confidence_score -= 10

    # Build explanation
    explanation = build_decision_explanation(
        decision, risk_score, income_stability_score, credit_score, dti_ratio
    )

    # Ensure confidence is in valid range
    confidence_score = max(0, min(100, confidence_score))

    return {
        "success": True,
        "applicant_id": applicant_id,
        "decision": decision.upper(),
        "risk_score": round(risk_score, 3),
        "confidence_level": confidence_score,
        "key_factors": decision_factors,
        "explanation": explanation,
        "recommendation": get_recommendation(decision, risk_score, dti_ratio),
    }


def build_decision_explanation(
    decision: str, risk_score: float, income_stability: float, credit_score: int, dti: float
) -> str:
    """Build human-readable explanation for the decision."""
    explanation = f"""
    DECISION: {decision.upper()}

    Analysis Summary:
    • Overall Risk Score: {risk_score:.1%} (0% = low risk, 100% = high risk)
    • Income Stability: {income_stability:.0f}/100
    • Credit Score: {credit_score}/850
    • Debt-to-Income Ratio: {dti:.1%}

    """

    if decision == "approve":
        explanation += """
    Rationale:
    The applicant demonstrates a strong financial profile with manageable risk levels.
    Income stability is solid, credit history is acceptable, and debt obligations
    are within reasonable limits. This application meets our approval criteria.
    """
    elif decision == "reject":
        explanation += """
    Rationale:
    The applicant's financial profile presents significant risk factors that exceed
    our lending parameters. This may include high debt levels, credit concerns,
    or other risk indicators that make approval inadvisable at this time.
    """
    else:  # review
        explanation += """
    Rationale:
    The applicant's profile presents mixed signals requiring manual review.
    While some factors are favorable, others warrant closer examination by
    our lending officers to determine final approval status.
    """

    return explanation.strip()


def get_recommendation(decision: str, risk_score: float, dti: float) -> str:
    """Get recommendation based on decision."""
    if decision == "approve":
        return "Application approved. Proceed with documentation and funding."
    elif decision == "reject":
        reasons = []
        if risk_score > 0.7:
            reasons.append("risk profile too high")
        if dti > 0.5:
            reasons.append("debt obligations too high")
        reason_str = " and ".join(reasons) if reasons else "financial criteria not met"
        return f"Application rejected due to {reason_str}. Applicant may reapply with improved profile."
    else:  # review
        return "Application flagged for manual review by lending committee. Additional documentation may be required."


def calculate_approval_probability(
    applicant_id: str,
    risk_factors: Dict[str, float],
) -> dict:
    """
    Calculate probability of approval based on multiple factors.

    Args:
        applicant_id: Unique applicant identifier
        risk_factors: Dictionary of risk factors and their values

    Returns:
        Dictionary with approval probability
    """
    # Weighted calculation
    weights = {
        "credit_score_factor": 0.35,
        "dti_factor": 0.30,
        "income_stability_factor": 0.20,
        "employment_factor": 0.15,
    }

    approval_probability = 0.0
    for factor, weight in weights.items():
        if factor in risk_factors:
            approval_probability += risk_factors[factor] * weight

    approval_probability = max(0, min(1, approval_probability))

    return {
        "success": True,
        "applicant_id": applicant_id,
        "approval_probability": round(approval_probability, 3),
        "approval_percentage": round(approval_probability * 100, 1),
    }


# MCP Tool definitions
MCP_TOOLS = [
    {
        "name": "synthesize_decision",
        "description": "Synthesize all analysis factors into a final loan decision",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                },
                "income_stability_score": {
                    "type": "number",
                    "description": "Income stability score (0-100)",
                },
                "employment_risk": {
                    "type": "string",
                    "description": "Employment risk level (low/medium/high)",
                },
                "dti_ratio": {
                    "type": "number",
                    "description": "Debt-to-income ratio",
                },
                "credit_score": {
                    "type": "integer",
                    "description": "Credit score",
                },
                "risk_score": {
                    "type": "number",
                    "description": "Overall risk score (0-1)",
                },
                "anomaly_detected": {
                    "type": "boolean",
                    "description": "Whether anomalies detected",
                },
            },
            "required": [
                "applicant_id",
                "income_stability_score",
                "employment_risk",
                "dti_ratio",
                "credit_score",
                "risk_score",
                "anomaly_detected",
            ],
        },
    },
    {
        "name": "calculate_approval_probability",
        "description": "Calculate approval probability based on risk factors",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                },
                "risk_factors": {
                    "type": "object",
                    "description": "Dictionary of risk factors with values",
                },
            },
            "required": ["applicant_id", "risk_factors"],
        },
    },
]


async def process_tool_call(tool_name: str, tool_input: dict) -> dict:
    """Process MCP tool calls."""
    if tool_name == "synthesize_decision":
        return synthesize_decision(
            tool_input.get("applicant_id", ""),
            tool_input.get("income_stability_score", 50),
            tool_input.get("employment_risk", "medium"),
            tool_input.get("dti_ratio", 0.5),
            tool_input.get("credit_score", 650),
            tool_input.get("risk_score", 0.5),
            tool_input.get("anomaly_detected", False),
        )
    elif tool_name == "calculate_approval_probability":
        return calculate_approval_probability(
            tool_input.get("applicant_id", ""),
            tool_input.get("risk_factors", {}),
        )
    else:
        return {"success": False, "error": f"Unknown tool: {tool_name}"}
