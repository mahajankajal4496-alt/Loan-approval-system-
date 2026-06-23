"""
LangGraph State definitions for workflow management.
Defines the state that flows through the orchestration workflow.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from datetime import datetime


@dataclass
class LoanApplicationState:
    """
    Central state object for tracking loan application through the workflow.
    This state is passed between all agents and updated at each step.
    """

    # Application basics
    application_id: str
    applicant_id: str
    loan_amount: float
    loan_tenure: int
    income: float
    employment_type: str
    credit_score: int
    existing_liabilities: float = 0.0
    location: str = ""

    # Profile Analysis Results
    applicant_profile: Optional[Dict[str, Any]] = None
    income_stability_score: float = 0.0
    employment_risk: str = "medium"
    credit_history_summary: str = ""
    payment_history: str = ""

    # Risk Analysis Results
    risk_analysis: Optional[Dict[str, Any]] = None
    debt_to_income_ratio: float = 0.0
    credit_score_risk_level: str = "medium"
    loan_amount_risk: str = "medium"
    anomaly_detected: bool = False
    anomalies: List[str] = field(default_factory=list)
    financial_risk_score: float = 0.0

    # Decision Results
    final_decision: str = "pending"  # approve, reject, review
    decision_confidence: float = 0.0
    overall_risk_score: float = 0.5
    decision_factors: List[str] = field(default_factory=list)
    decision_explanation: str = ""
    recommendation: Optional[str] = None

    # Compliance & Actions
    case_id: str = ""
    notification_sent: bool = False
    decision_logged: bool = False
    audit_id: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    processing_time_seconds: float = 0.0
    errors: List[str] = field(default_factory=list)
    workflow_stage: str = "validation"  # validation, profile_analysis, risk_analysis, decision, compliance

    def add_error(self, error: str) -> None:
        """Add an error message to the state."""
        self.errors.append(error)
        self.updated_at = datetime.utcnow()

    def mark_stage_complete(self, stage: str) -> None:
        """Mark a workflow stage as complete."""
        self.workflow_stage = stage
        self.updated_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary for JSON serialization."""
        return {
            "application_id": self.application_id,
            "applicant_id": self.applicant_id,
            "loan_amount": self.loan_amount,
            "income": self.income,
            "credit_score": self.credit_score,
            "applicant_profile": self.applicant_profile,
            "income_stability_score": self.income_stability_score,
            "employment_risk": self.employment_risk,
            "risk_analysis": self.risk_analysis,
            "debt_to_income_ratio": self.debt_to_income_ratio,
            "financial_risk_score": self.financial_risk_score,
            "final_decision": self.final_decision,
            "decision_confidence": self.decision_confidence,
            "overall_risk_score": self.overall_risk_score,
            "decision_factors": self.decision_factors,
            "decision_explanation": self.decision_explanation,
            "case_id": self.case_id,
            "workflow_stage": self.workflow_stage,
            "processing_time_seconds": self.processing_time_seconds,
            "errors": self.errors,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LoanApplicationState":
        """Create state from dictionary."""
        return cls(**{k: v for k, v in data.items() if hasattr(cls, k)})


# Helper functions for state management


def create_initial_state(
    application_id: str,
    applicant_id: str,
    loan_amount: float,
    loan_tenure: int,
    income: float,
    employment_type: str,
    credit_score: int,
    existing_liabilities: float = 0.0,
    location: str = "",
) -> LoanApplicationState:
    """
    Create an initial workflow state from application data.

    Args:
        application_id: Unique application identifier
        applicant_id: Unique applicant identifier
        loan_amount: Requested loan amount
        loan_tenure: Loan tenure in years
        income: Annual income
        employment_type: Type of employment
        credit_score: Credit score
        existing_liabilities: Existing liabilities
        location: Applicant location

    Returns:
        Initial LoanApplicationState
    """
    return LoanApplicationState(
        application_id=application_id,
        applicant_id=applicant_id,
        loan_amount=loan_amount,
        loan_tenure=loan_tenure,
        income=income,
        employment_type=employment_type,
        credit_score=credit_score,
        existing_liabilities=existing_liabilities,
        location=location,
        workflow_stage="validation",
    )


def validate_state(state: LoanApplicationState) -> tuple[bool, List[str]]:
    """
    Validate state has required fields.

    Args:
        state: State to validate

    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []

    if not state.applicant_id:
        errors.append("Applicant ID is required")

    if state.loan_amount <= 0:
        errors.append("Loan amount must be positive")

    if state.income <= 0:
        errors.append("Income must be positive")

    if not (300 <= state.credit_score <= 850):
        errors.append("Credit score must be between 300 and 850")

    return len(errors) == 0, errors
