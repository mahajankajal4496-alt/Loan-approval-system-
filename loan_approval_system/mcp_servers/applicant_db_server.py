"""
ApplicantDB MCP Server
Provides applicant profile information and credit history from simulated database.
"""

import json
import logging
from typing import Optional
from datetime import datetime

logger = logging.getLogger(__name__)

# Mock database of applicants with their information
APPLICANT_DATABASE = {
    "APP001": {
        "name": "John Smith",
        "age": 35,
        "income_stability_score": 85,
        "employment_risk": "low",
        "credit_history_summary": "Excellent credit history with 20 years of on-time payments. No defaults.",
        "years_in_current_employment": 8,
        "payment_history": "Perfect - all payments on time",
        "application_completeness": 95,
        "employment_type": "salaried",
    },
    "APP002": {
        "name": "Sarah Johnson",
        "age": 42,
        "income_stability_score": 72,
        "employment_risk": "medium",
        "credit_history_summary": "Good credit history with occasional late payments (2 years ago). Recently improved.",
        "years_in_current_employment": 3,
        "payment_history": "2 late payments in past 2 years, improving",
        "application_completeness": 88,
        "employment_type": "salaried",
    },
    "APP003": {
        "name": "Mike Davis",
        "age": 28,
        "income_stability_score": 55,
        "employment_risk": "high",
        "credit_history_summary": "Limited credit history. Recent credit inquiries. Job changed 6 months ago.",
        "years_in_current_employment": 0.5,
        "payment_history": "Limited history - 1 year of data available",
        "application_completeness": 75,
        "employment_type": "salaried",
    },
    "APP004": {
        "name": "Emily Chen",
        "age": 38,
        "income_stability_score": 78,
        "employment_risk": "medium",
        "credit_history_summary": "Self-employed business owner. Stable income for 5 years. Good payment history.",
        "years_in_current_employment": 5,
        "payment_history": "Consistent payments, business established",
        "application_completeness": 85,
        "employment_type": "self_employed",
    },
}


def get_applicant_profile(applicant_id: str) -> dict:
    """
    Retrieve applicant profile from mock database.

    Args:
        applicant_id: Unique applicant identifier

    Returns:
        Dictionary with applicant profile information or error message
    """
    logger.info(f"Fetching applicant profile for {applicant_id}")

    if applicant_id not in APPLICANT_DATABASE:
        return {
            "success": False,
            "error": f"Applicant {applicant_id} not found in database",
        }

    applicant = APPLICANT_DATABASE[applicant_id]
    return {
        "success": True,
        "applicant_id": applicant_id,
        "name": applicant["name"],
        "age": applicant["age"],
        "income_stability_score": applicant["income_stability_score"],
        "employment_risk": applicant["employment_risk"],
        "credit_history_summary": applicant["credit_history_summary"],
        "years_in_current_employment": applicant["years_in_current_employment"],
        "payment_history": applicant["payment_history"],
        "application_completeness": applicant["application_completeness"],
        "employment_type": applicant["employment_type"],
        "timestamp": datetime.utcnow().isoformat(),
    }


def get_credit_score_history(applicant_id: str) -> dict:
    """
    Retrieve credit score history for an applicant.

    Args:
        applicant_id: Unique applicant identifier

    Returns:
        Dictionary with credit score history
    """
    if applicant_id not in APPLICANT_DATABASE:
        return {"success": False, "error": f"Applicant {applicant_id} not found"}

    # Simulate credit score trends
    credit_histories = {
        "APP001": {"current": 785, "history": [750, 760, 770, 778, 785], "trend": "improving"},
        "APP002": {"current": 705, "history": [680, 690, 695, 700, 705], "trend": "improving"},
        "APP003": {"current": 620, "history": [605, 610, 615, 620], "trend": "stable"},
        "APP004": {"current": 740, "history": [720, 725, 735, 740], "trend": "improving"},
    }

    history = credit_histories.get(
        applicant_id,
        {"current": 650, "history": [640, 645, 650], "trend": "stable"},
    )

    return {"success": True, "applicant_id": applicant_id, **history}


def get_employment_verification(applicant_id: str) -> dict:
    """
    Verify employment status for an applicant.

    Args:
        applicant_id: Unique applicant identifier

    Returns:
        Dictionary with employment verification details
    """
    if applicant_id not in APPLICANT_DATABASE:
        return {"success": False, "error": f"Applicant {applicant_id} not found"}

    applicant = APPLICANT_DATABASE[applicant_id]
    return {
        "success": True,
        "applicant_id": applicant_id,
        "employment_type": applicant["employment_type"],
        "years_employed": applicant["years_in_current_employment"],
        "verification_status": "verified",
        "employment_risk_level": applicant["employment_risk"],
    }


# MCP Tool definitions - exported for framework use
MCP_TOOLS = [
    {
        "name": "get_applicant_profile",
        "description": "Retrieve applicant profile including income stability, employment risk, and credit history",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                }
            },
            "required": ["applicant_id"],
        },
    },
    {
        "name": "get_credit_score_history",
        "description": "Get credit score history and trend for an applicant",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                }
            },
            "required": ["applicant_id"],
        },
    },
    {
        "name": "get_employment_verification",
        "description": "Verify employment status and details for an applicant",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                }
            },
            "required": ["applicant_id"],
        },
    },
]


async def process_tool_call(tool_name: str, tool_input: dict) -> dict:
    """
    Process MCP tool calls. Called by the MCP framework.

    Args:
        tool_name: Name of the tool being called
        tool_input: Input parameters for the tool

    Returns:
        Tool execution result
    """
    if tool_name == "get_applicant_profile":
        return get_applicant_profile(tool_input.get("applicant_id", ""))
    elif tool_name == "get_credit_score_history":
        return get_credit_score_history(tool_input.get("applicant_id", ""))
    elif tool_name == "get_employment_verification":
        return get_employment_verification(tool_input.get("applicant_id", ""))
    else:
        return {"success": False, "error": f"Unknown tool: {tool_name}"}
