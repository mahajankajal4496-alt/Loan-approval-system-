"""
Streamlit Chatbot UI
User interface for loan application submission and decision display.
"""

import streamlit as st
import requests
import json
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.schemas import EmploymentType

# Page configuration
st.set_page_config(
    page_title="Loan Approval System",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Style configuration
st.markdown(
    """
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
    }
    .decision-approve {
        background-color: #90EE90;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .decision-reject {
        background-color: #FFB6C6;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .decision-review {
        background-color: #FFE4B5;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# API Configuration
API_BASE_URL = "http://localhost:8000"
API_SUBMIT_URL = f"{API_BASE_URL}/api/submit-application"
API_HEALTH_URL = f"{API_BASE_URL}/health"

# Session state initialization
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "last_application" not in st.session_state:
    st.session_state.last_application = None


def check_api_health():
    """Check if API server is running."""
    try:
        response = requests.get(API_HEALTH_URL, timeout=2)
        return response.status_code == 200
    except:
        return False


def submit_application(app_data: dict):
    """Submit application to API."""
    try:
        response = requests.post(API_SUBMIT_URL, json=app_data, timeout=30)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": response.text}
    except requests.exceptions.ConnectionError:
        return {"error": "Cannot connect to API server. Is it running on port 8000?"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}


def display_decision(decision_data: dict):
    """Display decision with formatted styling."""
    decision = decision_data.get("decision", "PENDING").upper()
    risk_score = decision_data.get("risk_score", 0)
    confidence = decision_data.get("confidence_level", 0)

    # Choose styling based on decision
    if decision == "APPROVE":
        st.success(f"✅ **{decision}**", icon="✅")
        style_class = "decision-approve"
    elif decision == "REJECT":
        st.error(f"❌ **{decision}**", icon="❌")
        style_class = "decision-reject"
    else:
        st.warning(f"⚠️ **{decision}**", icon="⚠️")
        style_class = "decision-review"

    # Display metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Decision", decision)
    with col2:
        st.metric("Risk Score", f"{risk_score:.1%}")
    with col3:
        st.metric("Confidence", f"{confidence}%")

    # Display explanation
    if "decision_explanation" in decision_data:
        st.markdown("### Explanation")
        st.write(decision_data["decision_explanation"])

    # Display key factors
    if "key_factors" in decision_data and decision_data["key_factors"]:
        st.markdown("### Key Decision Factors")
        for i, factor in enumerate(decision_data["key_factors"], 1):
            st.write(f"{i}. {factor}")

    # Display recommendation
    if "recommendation" in decision_data and decision_data["recommendation"]:
        st.markdown("### Recommendation")
        st.info(decision_data["recommendation"])

    # Display detailed analysis if available
    if "risk_analysis" in decision_data and decision_data["risk_analysis"]:
        st.markdown("### Financial Risk Analysis")
        risk = decision_data["risk_analysis"]
        analysis_col1, analysis_col2, analysis_col3 = st.columns(3)
        with analysis_col1:
            st.metric("DTI Ratio", f"{risk.get('debt_to_income_ratio', 0):.1%}")
        with analysis_col2:
            st.metric("Credit Risk", risk.get("credit_score_risk_level", "N/A"))
        with analysis_col3:
            st.metric("Loan Risk", risk.get("loan_amount_risk", "N/A"))


def main():
    """Main application."""
    st.title("💰 Loan Approval System")
    st.markdown("### Multi-Agent AI Powered Loan Decision Engine")

    # Check API health
    api_healthy = check_api_health()
    if not api_healthy:
        st.error(
            "⚠️ **API Server Not Available**  \n"
            "Please ensure the API server is running on http://localhost:8000  \n"
            "Run: `python run_system.py` in another terminal"
        )
        return

    st.success("✅ API Server Connected")

    # Create tabs
    tab1, tab2, tab3 = st.tabs(["📝 New Application", "📊 History", "ℹ️ About"])

    with tab1:
        st.markdown("## Submit Loan Application")

        with st.form("loan_application_form"):
            st.markdown("### Applicant Information")
            col1, col2 = st.columns(2)

            with col1:
                applicant_id = st.text_input(
                    "Applicant ID",
                    value="APP001",
                    help="Unique applicant identifier",
                )
                age = st.number_input(
                    "Age",
                    min_value=18,
                    max_value=100,
                    value=35,
                    help="Applicant age",
                )
                income = st.number_input(
                    "Annual Income ($)",
                    min_value=15000,
                    max_value=1000000,
                    value=75000,
                    step=5000,
                    help="Annual income in USD",
                )

            with col2:
                employment_type = st.selectbox(
                    "Employment Type",
                    options=[e.value for e in EmploymentType],
                    help="Type of employment",
                )
                credit_score = st.number_input(
                    "Credit Score",
                    min_value=300,
                    max_value=850,
                    value=720,
                    help="Credit score (300-850)",
                )
                location = st.text_input(
                    "Location",
                    value="CA",
                    help="State or location",
                )

            st.markdown("### Loan Details")
            col3, col4 = st.columns(2)

            with col3:
                loan_amount = st.number_input(
                    "Loan Amount ($)",
                    min_value=5000,
                    max_value=1000000,
                    value=200000,
                    step=10000,
                    help="Requested loan amount in USD",
                )
                loan_tenure = st.number_input(
                    "Loan Tenure (Years)",
                    min_value=1,
                    max_value=30,
                    value=10,
                    help="Loan tenure in years",
                )

            with col4:
                existing_liabilities = st.number_input(
                    "Existing Liabilities ($)",
                    min_value=0,
                    max_value=500000,
                    value=50000,
                    step=5000,
                    help="Total existing liabilities in USD",
                )

            # Submit button
            submit_button = st.form_submit_button("Submit Application", use_container_width=True)

            if submit_button:
                # Prepare application data
                app_data = {
                    "applicant_id": applicant_id,
                    "age": age,
                    "income": income,
                    "employment_type": employment_type,
                    "credit_score": credit_score,
                    "loan_amount": loan_amount,
                    "loan_tenure": loan_tenure,
                    "existing_liabilities": existing_liabilities,
                    "location": location,
                }

                st.info("Processing application...")

                # Submit to API
                result = submit_application(app_data)

                if "error" in result:
                    st.error(f"Error: {result['error']}")
                else:
                    # Store in session and display
                    st.session_state.last_application = result
                    st.session_state.chat_history.append(
                        {
                            "timestamp": datetime.now(),
                            "applicant_id": applicant_id,
                            "result": result,
                        }
                    )

                    # Display decision
                    st.markdown("---")
                    st.markdown("## Decision Result")
                    display_decision(result)

                    # Show application ID
                    st.info(
                        f"Application ID: **{result.get('application_id')}**  \n"
                        f"Case ID: **{result.get('key_factors', [])}**"
                    )

                    # Processing time
                    st.caption(
                        f"Processing time: {result.get('processing_time_seconds', 0):.2f} seconds"
                    )

    with tab2:
        st.markdown("## Application History")

        if st.session_state.chat_history:
            for i, entry in enumerate(reversed(st.session_state.chat_history), 1):
                with st.expander(
                    f"Application {i} - {entry['applicant_id']} - {entry['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}"
                ):
                    result = entry["result"]
                    display_decision(result)
        else:
            st.info("No applications submitted yet.")

    with tab3:
        st.markdown("## About This System")
        st.write(
            """
        ### Agentic AI Intelligent Loan Approval System

        This system uses a **multi-agent architecture** to automate loan application analysis:

        #### Workflow:
        1. **Applicant Profile Agent** - Analyzes employment history and credit profile
        2. **Financial Risk Agent** - Calculates risk metrics (DTI, credit risk, anomalies)
        3. **Loan Decision Agent** - Synthesizes all analysis into final decision
        4. **Compliance Agent** - Logs decision and sends notifications

        #### Technologies:
        - **Orchestration**: LangGraph for workflow management
        - **AI Model**: Claude Sonnet 4.6
        - **Communication**: MCP (Model Context Protocol) servers
        - **API**: FastAPI for REST endpoints
        - **UI**: Streamlit for user interface

        #### Decision Criteria:
        - Risk Score < 30%: **APPROVE**
        - Risk Score 30-70%: **REVIEW**
        - Risk Score > 70%: **REJECT**

        #### Key Features:
        - 📊 Real-time risk assessment
        - 🤖 Explainable AI decisions
        - 📋 Audit trail and compliance logging
        - ⚡ Fast processing (typically < 10 seconds)
        """
        )

        st.markdown("### System Status")
        if api_healthy:
            st.success("✅ API Server: Connected")
        else:
            st.error("❌ API Server: Disconnected")


if __name__ == "__main__":
    main()
