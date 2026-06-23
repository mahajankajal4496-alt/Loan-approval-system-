# 🏦 Agentic AI Intelligent Loan Approval System

A production-ready multi-agent AI system for automating loan application analysis using Claude AI, LangGraph orchestration, and MCP-based communication.

## 📋 Project Overview

This system demonstrates a sophisticated agentic AI architecture where multiple specialized agents collaborate to evaluate loan applications and provide explainable, auditable decisions.

### Key Features
- ✅ **Multi-Agent Architecture** - 4 specialized agents with distinct responsibilities
- ✅ **Explainable AI** - Detailed decision reasoning with key factors
- ✅ **MCP Communication** - Model Context Protocol servers for agent communication
- ✅ **Complete Workflow** - From application submission to compliance logging
- ✅ **Professional UI** - Streamlit chatbot interface
- ✅ **REST API** - FastAPI endpoints for programmatic access
- ✅ **Production-Ready** - Comprehensive error handling and logging

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Streamlit UI                         │
│              (Loan Application Chatbot)                 │
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│                   FastAPI Gateway                       │
│           (REST API: /api/submit-application)          │
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│           LangGraph Orchestrator                        │
│          (Workflow & State Management)                 │
└─────┬─────────────┬──────────────┬──────────────────────┘
      │             │              │
      ▼             ▼              ▼
   ┌─────────────────────────────────────────┐
   │    Multi-Agent Processing Layer         │
   ├─────────────────────────────────────────┤
   │ 1. Applicant Profile Agent              │
   │    └─> ApplicantDB MCP Server           │
   │                                         │
   │ 2. Financial Risk Agent                 │
   │    └─> RiskRules MCP Server             │
   │                                         │
   │ 3. Loan Decision Agent                  │
   │    └─> DecisionSynthesis MCP Server     │
   │                                         │
   │ 4. Compliance Agent                     │
   │    └─> NotificationSystem MCP Server    │
   └─────────────────────────────────────────┘
```

## 🎯 Agent Responsibilities

### 1. Applicant Profile Agent
- Retrieves applicant information from database
- Analyzes employment history and stability
- Evaluates credit history and payment patterns
- **Output**: Income stability score, employment risk, credit summary

### 2. Financial Risk Agent
- Calculates debt-to-income (DTI) ratio
- Assesses credit score risk level
- Analyzes loan amount risk
- Detects financial anomalies
- **Output**: Risk metrics, anomaly detection, detailed reasoning

### 3. Loan Decision Agent
- Synthesizes all analysis and risk assessments
- Makes final decision: APPROVE / REJECT / REVIEW
- Calculates confidence level
- Identifies key decision factors
- **Output**: Final decision with confidence and explanation

### 4. Compliance & Action Orchestrator Agent
- Creates case records for tracking
- Logs decisions to audit trail
- Sends notifications to applicants
- Ensures regulatory compliance
- **Output**: Case ID, audit trail, notification status

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Anthropic API Key (Claude Sonnet 4.6)

### Installation

1. **Clone the repository** (or use the project directory):
```bash
cd /home/ubuntu
```

2. **Set up environment variables**:
```bash
# Copy the environment template
cp loan_approval_system/.env.example loan_approval_system/.env

# Edit and add your API key
export ANTHROPIC_API_KEY="your_api_key_here"
```

3. **Install dependencies**:
```bash
pip install -r loan_approval_system/requirements.txt
```

4. **Run the system**:
```bash
python run_system.py
```

The system will start three services:
- **FastAPI Server**: http://localhost:8000
- **Streamlit UI**: http://localhost:8501
- **MCP Servers**: Running in background

### ✅ Verify Installation

Open your browser:
- **UI**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📖 Usage

### Via Streamlit UI

1. Go to http://localhost:8501
2. Fill in applicant information:
   - Applicant ID
   - Age, Income, Employment Type
   - Credit Score
   - Loan Amount, Tenure, Liabilities, Location
3. Click "Submit Application"
4. View decision with detailed analysis

### Via REST API

```bash
curl -X POST http://localhost:8000/api/submit-application \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "income": 75000,
    "employment_type": "salaried",
    "credit_score": 720,
    "loan_amount": 200000,
    "loan_tenure": 10,
    "existing_liabilities": 50000,
    "location": "CA"
  }'
```

### Via Python

```python
import requests

api_url = "http://localhost:8000/api/submit-application"

application = {
    "applicant_id": "APP001",
    "age": 35,
    "income": 75000,
    "employment_type": "salaried",
    "credit_score": 720,
    "loan_amount": 200000,
    "loan_tenure": 10,
    "existing_liabilities": 50000,
    "location": "CA"
}

response = requests.post(api_url, json=application)
decision = response.json()

print(f"Decision: {decision['decision']}")
print(f"Confidence: {decision['confidence_level']}%")
print(f"Explanation: {decision['decision_explanation']}")
```

## 📊 Example Applicant Data

The system includes mock data for testing. Sample applicants:

```
APP001 - John Smith: Excellent credit, low risk (likely APPROVE)
APP002 - Sarah Johnson: Good credit, medium risk (likely REVIEW)
APP003 - Mike Davis: Limited history, high risk (likely REJECT)
APP004 - Emily Chen: Self-employed, medium risk (likely REVIEW)
```

## 🔄 Decision Logic

```
Risk Score < 30%  →  APPROVE (low risk)
Risk Score 30-70% →  REVIEW (marginal - manual review)
Risk Score > 70%  →  REJECT (high risk)
```

Decision factors include:
- Income stability (40%)
- Debt-to-income ratio (30%)
- Credit score (20%)
- Employment stability (10%)

## 📂 Project Structure

```
loan_approval_system/
├── api/
│   ├── __init__.py
│   ├── main.py                 # FastAPI server
│   └── schemas.py              # Pydantic models
├── agents/
│   ├── __init__.py
│   ├── base_agent.py           # Base agent class
│   ├── applicant_agent.py      # Profile analysis
│   ├── risk_agent.py           # Risk assessment
│   ├── decision_agent.py       # Decision synthesis
│   └── compliance_agent.py     # Compliance & logging
├── mcp_servers/
│   ├── __init__.py
│   ├── applicant_db_server.py  # ApplicantDB MCP
│   ├── risk_rules_server.py    # RiskRules MCP
│   ├── decision_synthesis_server.py  # DecisionSynthesis MCP
│   └── notification_server.py  # NotificationSystem MCP
├── orchestration/
│   ├── __init__.py
│   ├── state.py                # LangGraph state
│   └── orchestrator.py         # Workflow orchestration
├── ui/
│   ├── __init__.py
│   └── streamlit_app.py        # Streamlit UI
├── __init__.py
├── config.py                   # Configuration
├── requirements.txt            # Dependencies
├── .env                        # Environment variables
└── .env.example               # Environment template

run_system.py                  # Main entry point
README.md                      # This file
```

## 🔧 Configuration

Edit `loan_approval_system/config.py` to customize:
- Agent prompts and system messages
- Decision thresholds (APPROVE_THRESHOLD, REJECT_THRESHOLD)
- MCP server ports and addresses
- Logging levels and output

## 📡 API Endpoints

### Submit Application
```
POST /api/submit-application
Content-Type: application/json

{
  "applicant_id": "string",
  "age": integer,
  "income": float,
  "employment_type": "salaried|self_employed|business_owner|retired|unemployed",
  "credit_score": integer (300-850),
  "loan_amount": float,
  "loan_tenure": integer,
  "existing_liabilities": float,
  "location": "string"
}

Response: LoanApplicationResponse with decision and analysis
```

### Get Application Status
```
GET /api/application-status/{application_id}

Response: LoanApplicationResponse
```

### Get Agent Information
```
GET /api/agents/info

Response: Agent configurations and capabilities
```

### Get System Statistics
```
GET /api/stats

Response: Processing statistics and metrics
```

### Health Check
```
GET /health

Response: System health status
```

## 🧪 Testing

### Test with Sample Applications

```python
# Run individual tests
python -c "
from loan_approval_system.orchestration.orchestrator import LoanApplicationOrchestrator

orchestrator = LoanApplicationOrchestrator()

# Test case 1: Strong applicant (likely APPROVE)
result = orchestrator.process_application(
    applicant_id='APP001',
    loan_amount=200000,
    loan_tenure=10,
    income=75000,
    employment_type='salaried',
    credit_score=785,
    existing_liabilities=50000,
    location='CA'
)
print(f'Test 1 Decision: {result[\"decision\"]} (Risk: {result[\"risk_score\"]})')

# Test case 2: Risky applicant (likely REJECT)
result = orchestrator.process_application(
    applicant_id='APP003',
    loan_amount=150000,
    loan_tenure=5,
    income=35000,
    employment_type='salaried',
    credit_score=620,
    existing_liabilities=100000,
    location='TX'
)
print(f'Test 2 Decision: {result[\"decision\"]} (Risk: {result[\"risk_score\"]})')
"
```

## 🎓 Learning Resources

### Understanding the Architecture
1. **Agents**: Each agent is specialized with a clear responsibility
2. **MCP Servers**: Provide standardized tool interface for agents
3. **Orchestrator**: Manages workflow and state flow between agents
4. **State Management**: LangGraph state tracks data through pipeline

### Code Walkthrough
- Start with `run_system.py` - Understand system startup
- Review `config.py` - See how it's configured
- Check `orchestration/orchestrator.py` - Core workflow logic
- Examine individual agents - See how they process data
- Study MCP servers - Understand tool definitions

## 🐛 Troubleshooting

### API Server Won't Start
```
Error: Address already in use
→ Change port in .env or kill existing process
```

### Streamlit Connection Error
```
Error: Cannot connect to API server
→ Ensure run_system.py is running and API is on port 8000
```

### Missing Dependencies
```
Error: ModuleNotFoundError
→ Install: pip install -r loan_approval_system/requirements.txt
```

### No ANTHROPIC_API_KEY
```
Error: API key not set
→ export ANTHROPIC_API_KEY="your_key_here"
```

## 📝 Logging

View system logs:
```bash
# Follow API logs
tail -f loan_approval_system/logs/loan_approval.log

# View Streamlit logs
streamlit logs
```

## 🚀 Production Deployment

For production deployment:

1. **Use a database** instead of in-memory storage
2. **Add authentication** to API endpoints
3. **Use connection pooling** for database connections
4. **Monitor performance** with APM tools
5. **Set up alerting** for anomalies
6. **Use load balancing** for horizontal scaling
7. **Implement rate limiting** for API
8. **Add request caching** for performance

## 📚 Technology Stack

- **Orchestration**: LangGraph 0.2+
- **Framework**: LangChain 0.3+
- **AI Model**: Anthropic Claude Sonnet 4.6
- **API**: FastAPI 0.104+
- **UI**: Streamlit 1.28+
- **Communication**: FastMCP 0.2+
- **Database**: Python Pydantic (mock in-memory)
- **Server**: Uvicorn 0.24+
- **Python**: 3.9+

## 📄 License

This project is for educational purposes as part of the agentic AI case study.

## 🤝 Contributing

This is a reference implementation. Feel free to fork and customize for your needs.

## 💬 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review logs in `loan_approval_system/logs/`
3. Check API docs at http://localhost:8000/docs
4. Review code comments for implementation details

---

**Happy Learning! 🚀**

Built with ❤️ using Claude AI and LangGraph
