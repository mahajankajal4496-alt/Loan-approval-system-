"""
Configuration management for the Loan Approval System.
Loads settings from environment variables with defaults.
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
load_dotenv()

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", 8501))

# MCP Server Ports
APPLICANT_DB_PORT = int(os.getenv("APPLICANT_DB_PORT", 8001))
RISK_RULES_PORT = int(os.getenv("RISK_RULES_PORT", 8002))
DECISION_SYNTHESIS_PORT = int(os.getenv("DECISION_SYNTHESIS_PORT", 8003))
NOTIFICATION_SYSTEM_PORT = int(os.getenv("NOTIFICATION_SYSTEM_PORT", 8004))

# Anthropic Claude Configuration
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-sonnet-4-6"  # Using latest Sonnet model

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "loan_approval.log")

# Decision Thresholds
# Risk score ranges: 0-1, where 1 is highest risk
DECISION_APPROVE_THRESHOLD = float(os.getenv("DECISION_APPROVE_THRESHOLD", 0.3))
DECISION_REJECT_THRESHOLD = float(os.getenv("DECISION_REJECT_THRESHOLD", 0.7))

# Agent Prompts and Configuration
APPLICANT_AGENT_PROMPT = """You are an Applicant Profile Analysis Agent.
Your role is to analyze applicant information and provide insights about:
1. Income Stability Score (0-100)
2. Employment Risk Assessment
3. Credit History Summary
4. Application Completeness

Use the provided applicant data and analyze for potential risks or strengths."""

RISK_AGENT_PROMPT = """You are a Financial Risk Analysis Agent.
Your role is to calculate and assess financial risks:
1. Debt-to-Income Ratio
2. Credit Score Risk Level
3. Loan Amount Risk Assessment
4. Anomaly Detection
5. Provide detailed reasoning for risk assessment

Be thorough and consider all available financial indicators."""

DECISION_AGENT_PROMPT = """You are a Loan Decision Agent.
Your role is to synthesize all analysis and make the final decision:
1. Review all risk assessments and applicant information
2. Make a clear decision: APPROVE, REJECT, or REVIEW
3. Provide a confidence level (0-100)
4. List the key decision factors
5. Explain your reasoning clearly

Balance risk assessment with business objectives."""

COMPLIANCE_AGENT_PROMPT = """You are a Compliance & Action Orchestrator Agent.
Your role is to:
1. Log the decision and rationale
2. Generate a unique Case ID
3. Prepare notification message
4. Record audit trail
5. Return confirmation of actions taken

Ensure all actions are logged for compliance and auditing."""

# MCP Servers Configuration
MCP_SERVERS = {
    "ApplicantDB": {
        "port": APPLICANT_DB_PORT,
        "host": "127.0.0.1",
        "module": "loan_approval_system.mcp_servers.applicant_db_server",
    },
    "RiskRules": {
        "port": RISK_RULES_PORT,
        "host": "127.0.0.1",
        "module": "loan_approval_system.mcp_servers.risk_rules_server",
    },
    "DecisionSynthesis": {
        "port": DECISION_SYNTHESIS_PORT,
        "host": "127.0.0.1",
        "module": "loan_approval_system.mcp_servers.decision_synthesis_server",
    },
    "NotificationSystem": {
        "port": NOTIFICATION_SYSTEM_PORT,
        "host": "127.0.0.1",
        "module": "loan_approval_system.mcp_servers.notification_server",
    },
}

# Project Paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"

# Create necessary directories
LOGS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
