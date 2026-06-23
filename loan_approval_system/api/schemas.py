"""
Pydantic schemas for request/response validation.
Defines all data models used throughout the system.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum


class EmploymentType(str, Enum):
    """Employment type enumeration."""
    SALARIED = "salaried"
    SELF_EMPLOYED = "self_employed"
    BUSINESS_OWNER = "business_owner"
    RETIRED = "retired"
    UNEMPLOYED = "unemployed"


class DecisionType(str, Enum):
    """Loan decision type."""
    APPROVE = "approve"
    REJECT = "reject"
    REVIEW = "review"


class LoanApplication(BaseModel):
    """
    Represents a loan application submitted by an applicant.
    Input model for the loan approval system.
    """
    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=100, description="Applicant age")
    income: float = Field(..., gt=0, description="Annual income in USD")
    employment_type: EmploymentType = Field(..., description="Employment type")
    credit_score: int = Field(..., ge=300, le=850, description="Credit score (300-850)")
    loan_amount: float = Field(..., gt=0, description="Requested loan amount in USD")
    loan_tenure: int = Field(..., ge=1, le=30, description="Loan tenure in years")
    existing_liabilities: float = Field(default=0, ge=0, description="Total existing liabilities in USD")
    location: str = Field(..., description="Applicant location/state")
    application_timestamp: datetime = Field(default_factory=datetime.utcnow, description="When application was submitted")

    @validator('income')
    def validate_income(cls, v):
        """Validate that income is reasonable."""
        if v < 15000:
            raise ValueError("Income must be at least $15,000 annually")
        return v

    @validator('loan_amount')
    def validate_loan_amount(cls, v):
        """Validate that loan amount is reasonable."""
        if v < 5000:
            raise ValueError("Loan amount must be at least $5,000")
        if v > 1000000:
            raise ValueError("Loan amount cannot exceed $1,000,000")
        return v


class ApplicantProfile(BaseModel):
    """
    Applicant profile analysis from the Applicant Profile Agent.
    Output from ApplicantDB MCP server.
    """
    applicant_id: str
    income_stability_score: float = Field(..., ge=0, le=100, description="Income stability score")
    employment_risk: str = Field(..., description="Employment risk level: low/medium/high")
    credit_history_summary: str = Field(..., description="Summary of credit history")
    application_completeness: float = Field(..., ge=0, le=100, description="Application completeness percentage")
    years_in_current_employment: int = Field(default=0, description="Years in current employment")
    payment_history: str = Field(default="", description="Historical payment record")


class RiskAnalysis(BaseModel):
    """
    Financial risk analysis output from the Financial Risk Agent.
    Output from RiskRulesDB MCP server.
    """
    applicant_id: str
    debt_to_income_ratio: float = Field(..., ge=0, description="Debt to income ratio")
    credit_score_risk_level: str = Field(..., description="Risk level based on credit score: low/medium/high")
    loan_amount_risk: str = Field(..., description="Risk assessment of loan amount: low/medium/high")
    anomaly_detected: bool = Field(default=False, description="Whether anomalies detected in application")
    anomaly_description: str = Field(default="", description="Description of detected anomalies")
    risk_score: float = Field(..., ge=0, le=1, description="Overall risk score (0=low, 1=high)")
    reasoning: str = Field(..., description="Detailed reasoning for risk assessment")


class LoanDecision(BaseModel):
    """
    Final loan decision from the Loan Decision Agent.
    Output from DecisionSynthesis MCP server.
    """
    applicant_id: str
    decision: DecisionType = Field(..., description="Final decision: approve/reject/review")
    risk_score: float = Field(..., ge=0, le=1, description="Overall risk score")
    confidence_level: float = Field(..., ge=0, le=100, description="Confidence in decision")
    key_factors: list[str] = Field(default_factory=list, description="Key factors influencing decision")
    explanation: str = Field(..., description="Detailed explanation of decision")
    recommendation: Optional[str] = Field(default=None, description="Recommendation if review needed")


class ComplianceAction(BaseModel):
    """
    Compliance and action tracking from the Compliance Agent.
    Output from NotificationSystem MCP server.
    """
    applicant_id: str
    case_id: str = Field(..., description="Unique case identifier")
    action_taken: str = Field(..., description="Action taken: notification_sent/pending/escalated")
    notification_sent: bool = Field(..., description="Whether notification was sent")
    decision_logged: bool = Field(..., description="Whether decision was logged to audit trail")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="When action was taken")
    summary: str = Field(..., description="Summary of compliance actions")


class LoanApplicationResponse(BaseModel):
    """
    Complete response from the loan approval system.
    Contains decision and all supporting analysis.
    """
    application_id: str
    applicant_id: str
    decision: DecisionType
    risk_score: float
    confidence_level: float
    applicant_profile: Optional[ApplicantProfile] = None
    risk_analysis: Optional[RiskAnalysis] = None
    decision_details: Optional[LoanDecision] = None
    compliance_action: Optional[ComplianceAction] = None
    explanation: str
    key_factors: list[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    processing_time_seconds: float = Field(default=0, description="Time taken to process application")


class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    services: Dict[str, str] = Field(default_factory=dict)
