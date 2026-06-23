"""
NotificationSystem MCP Server
Handles logging, notifications, and compliance tracking.
"""

import logging
import json
from datetime import datetime
from typing import List
import uuid

logger = logging.getLogger(__name__)

# In-memory storage for audit trail (in production, this would be a database)
AUDIT_LOG = []
NOTIFICATION_LOG = []


def send_notification(
    applicant_id: str,
    decision: str,
    case_id: str,
    email: str = None,
    phone: str = None,
) -> dict:
    """
    Send notification to applicant about decision and log to audit trail.

    Args:
        applicant_id: Unique applicant identifier
        decision: Decision made (APPROVE/REJECT/REVIEW)
        case_id: Unique case identifier
        email: Email address for notification
        phone: Phone number for notification

    Returns:
        Dictionary with notification status
    """
    logger.info(f"Sending notification for case {case_id}")

    notification_record = {
        "timestamp": datetime.utcnow().isoformat(),
        "applicant_id": applicant_id,
        "case_id": case_id,
        "decision": decision,
        "notification_id": str(uuid.uuid4()),
        "channels": [],
    }

    # Simulate sending email
    if email:
        notification_record["channels"].append("email")
        logger.info(f"Email notification sent to {email}")

    # Simulate sending SMS
    if phone:
        notification_record["channels"].append("sms")
        logger.info(f"SMS notification sent to {phone}")

    if not email and not phone:
        notification_record["channels"].append("system")

    NOTIFICATION_LOG.append(notification_record)

    return {
        "success": True,
        "notification_sent": True,
        "notification_id": notification_record["notification_id"],
        "case_id": case_id,
        "applicant_id": applicant_id,
        "channels_used": notification_record["channels"],
        "timestamp": notification_record["timestamp"],
    }


def log_decision(
    applicant_id: str,
    case_id: str,
    decision: str,
    risk_score: float,
    confidence_level: float,
    key_factors: List[str],
    explanation: str,
) -> dict:
    """
    Log loan decision to audit trail for compliance and auditing.

    Args:
        applicant_id: Unique applicant identifier
        case_id: Unique case identifier
        decision: Decision made
        risk_score: Overall risk score
        confidence_level: Confidence in decision
        key_factors: Key factors that influenced decision
        explanation: Detailed explanation

    Returns:
        Dictionary with logging confirmation
    """
    logger.info(f"Logging decision for case {case_id}")

    audit_record = {
        "timestamp": datetime.utcnow().isoformat(),
        "applicant_id": applicant_id,
        "case_id": case_id,
        "decision": decision,
        "risk_score": risk_score,
        "confidence_level": confidence_level,
        "key_factors": key_factors,
        "explanation": explanation,
        "logged_by": "automated_system",
        "audit_id": str(uuid.uuid4()),
    }

    AUDIT_LOG.append(audit_record)

    logger.debug(f"Audit record stored with ID {audit_record['audit_id']}")

    return {
        "success": True,
        "decision_logged": True,
        "audit_id": audit_record["audit_id"],
        "case_id": case_id,
        "applicant_id": applicant_id,
        "timestamp": audit_record["timestamp"],
    }


def create_case_record(
    applicant_id: str,
    decision: str,
    application_data: dict,
) -> dict:
    """
    Create a case record for tracking and management.

    Args:
        applicant_id: Unique applicant identifier
        decision: Decision made
        application_data: Original application data

    Returns:
        Dictionary with case information
    """
    case_id = f"CASE-{str(uuid.uuid4())[:8].upper()}"

    case_record = {
        "case_id": case_id,
        "applicant_id": applicant_id,
        "decision": decision,
        "created_at": datetime.utcnow().isoformat(),
        "status": "created",
        "application_data": application_data,
    }

    logger.info(f"Case record created: {case_id}")

    return {
        "success": True,
        "case_id": case_id,
        "applicant_id": applicant_id,
        "status": "created",
        "created_at": case_record["created_at"],
    }


def get_audit_trail(applicant_id: str = None, case_id: str = None) -> dict:
    """
    Retrieve audit trail records for compliance verification.

    Args:
        applicant_id: Optional filter by applicant
        case_id: Optional filter by case

    Returns:
        Dictionary with audit records
    """
    records = AUDIT_LOG

    if applicant_id:
        records = [r for r in records if r["applicant_id"] == applicant_id]

    if case_id:
        records = [r for r in records if r["case_id"] == case_id]

    return {
        "success": True,
        "total_records": len(records),
        "records": records,
    }


def get_notification_status(case_id: str) -> dict:
    """
    Get notification status for a case.

    Args:
        case_id: Unique case identifier

    Returns:
        Dictionary with notification details
    """
    notifications = [n for n in NOTIFICATION_LOG if n["case_id"] == case_id]

    if not notifications:
        return {"success": True, "case_id": case_id, "notifications": []}

    return {
        "success": True,
        "case_id": case_id,
        "total_notifications": len(notifications),
        "notifications": notifications,
    }


def escalate_case(case_id: str, reason: str) -> dict:
    """
    Escalate a case for manual review.

    Args:
        case_id: Unique case identifier
        reason: Reason for escalation

    Returns:
        Dictionary with escalation confirmation
    """
    escalation_record = {
        "case_id": case_id,
        "escalated_at": datetime.utcnow().isoformat(),
        "reason": reason,
        "escalation_id": str(uuid.uuid4()),
        "status": "escalated",
    }

    logger.warning(f"Case {case_id} escalated: {reason}")

    return {
        "success": True,
        "case_id": case_id,
        "escalation_id": escalation_record["escalation_id"],
        "status": "escalated",
        "escalated_at": escalation_record["escalated_at"],
    }


# MCP Tool definitions
MCP_TOOLS = [
    {
        "name": "send_notification",
        "description": "Send notification to applicant and log to system",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                },
                "decision": {
                    "type": "string",
                    "description": "Decision (APPROVE/REJECT/REVIEW)",
                },
                "case_id": {
                    "type": "string",
                    "description": "Unique case identifier",
                },
                "email": {
                    "type": "string",
                    "description": "Email address for notification",
                },
                "phone": {
                    "type": "string",
                    "description": "Phone number for SMS notification",
                },
            },
            "required": ["applicant_id", "decision", "case_id"],
        },
    },
    {
        "name": "log_decision",
        "description": "Log decision to audit trail for compliance",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                },
                "case_id": {
                    "type": "string",
                    "description": "Unique case identifier",
                },
                "decision": {
                    "type": "string",
                    "description": "Decision made",
                },
                "risk_score": {
                    "type": "number",
                    "description": "Overall risk score",
                },
                "confidence_level": {
                    "type": "number",
                    "description": "Confidence in decision",
                },
                "key_factors": {
                    "type": "array",
                    "description": "Key factors influencing decision",
                },
                "explanation": {
                    "type": "string",
                    "description": "Detailed explanation",
                },
            },
            "required": [
                "applicant_id",
                "case_id",
                "decision",
                "risk_score",
                "confidence_level",
                "key_factors",
                "explanation",
            ],
        },
    },
    {
        "name": "create_case_record",
        "description": "Create a case record for tracking",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique applicant identifier",
                },
                "decision": {
                    "type": "string",
                    "description": "Decision made",
                },
                "application_data": {
                    "type": "object",
                    "description": "Original application data",
                },
            },
            "required": ["applicant_id", "decision", "application_data"],
        },
    },
    {
        "name": "get_audit_trail",
        "description": "Retrieve audit trail for compliance",
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Filter by applicant ID",
                },
                "case_id": {
                    "type": "string",
                    "description": "Filter by case ID",
                },
            },
        },
    },
]


async def process_tool_call(tool_name: str, tool_input: dict) -> dict:
    """Process MCP tool calls."""
    if tool_name == "send_notification":
        return send_notification(
            tool_input.get("applicant_id", ""),
            tool_input.get("decision", ""),
            tool_input.get("case_id", ""),
            tool_input.get("email"),
            tool_input.get("phone"),
        )
    elif tool_name == "log_decision":
        return log_decision(
            tool_input.get("applicant_id", ""),
            tool_input.get("case_id", ""),
            tool_input.get("decision", ""),
            tool_input.get("risk_score", 0),
            tool_input.get("confidence_level", 0),
            tool_input.get("key_factors", []),
            tool_input.get("explanation", ""),
        )
    elif tool_name == "create_case_record":
        return create_case_record(
            tool_input.get("applicant_id", ""),
            tool_input.get("decision", ""),
            tool_input.get("application_data", {}),
        )
    elif tool_name == "get_audit_trail":
        return get_audit_trail(
            tool_input.get("applicant_id"),
            tool_input.get("case_id"),
        )
    else:
        return {"success": False, "error": f"Unknown tool: {tool_name}"}
