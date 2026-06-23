# ⚡ Quick Start Guide - Loan Approval System

Get the system running in 5 minutes!

## Step 1: Set Your API Key

```bash
# Set your Anthropic API key
export ANTHROPIC_API_KEY="your_api_key_here"

# Verify it's set
echo $ANTHROPIC_API_KEY
```

## Step 2: Install Dependencies

```bash
# Install required packages
pip install -r loan_approval_system/requirements.txt

# Verify installation
python -c "import anthropic, fastapi, streamlit; print('✅ All dependencies installed')"
```

## Step 3: Start the System

```bash
# Run from the project root directory
python run_system.py
```

You should see:
```
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║  🏦  Agentic AI Intelligent Loan Approval System                  ║
║                                                                    ║
...
✅ System Started Successfully!

📊 Access the system at:
   • Streamlit UI: http://localhost:8501
   • FastAPI Docs: http://localhost:8000/docs
```

## Step 4: Use the System

### Option A: Web UI (Easiest)
1. Open http://localhost:8501 in your browser
2. Fill in application details
3. Click "Submit Application"
4. View decision instantly

### Option B: REST API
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

### Option C: Python Script
```python
from loan_approval_system.orchestration.orchestrator import LoanApplicationOrchestrator

orchestrator = LoanApplicationOrchestrator()

result = orchestrator.process_application(
    applicant_id="APP001",
    loan_amount=200000,
    loan_tenure=10,
    income=75000,
    employment_type="salaried",
    credit_score=720,
    existing_liabilities=50000,
    location="CA"
)

print(f"Decision: {result['decision']}")
print(f"Risk Score: {result['risk_score']}")
print(f"Confidence: {result['confidence_level']}%")
```

## Test Data (Built-in)

Try these applicant IDs for different scenarios:

| Applicant | Profile | Expected |
|-----------|---------|----------|
| APP001 | Excellent credit, 8yr employment | ✅ APPROVE |
| APP002 | Good credit, recent improvement | ⚠️ REVIEW |
| APP003 | Limited history, new job | ❌ REJECT |
| APP004 | Self-employed, stable 5yrs | ⚠️ REVIEW |

## 🔍 Check Everything Works

### Health Check
```bash
curl http://localhost:8000/health
```

### API Documentation
Visit: http://localhost:8000/docs

### Streamlit UI
Visit: http://localhost:8501

### System Stats
```bash
curl http://localhost:8000/api/stats
```

## 📊 Example Response

```json
{
  "application_id": "APP-ABC12345",
  "decision": "approve",
  "risk_score": 0.25,
  "confidence_level": 85,
  "key_factors": [
    "Low overall risk score",
    "Strong income stability",
    "Healthy DTI ratio of 0.35",
    "Excellent credit score"
  ],
  "decision_explanation": "The applicant demonstrates a strong financial profile with manageable risk levels...",
  "processing_time_seconds": 3.45
}
```

## 🆘 Troubleshooting

### ❌ "API Server Not Available"
```bash
# Make sure run_system.py is running in another terminal
# Check port 8000 is not in use:
lsof -i :8000
```

### ❌ "ModuleNotFoundError"
```bash
# Reinstall dependencies
pip install --upgrade -r loan_approval_system/requirements.txt
```

### ❌ "ANTHROPIC_API_KEY not set"
```bash
# Set your API key
export ANTHROPIC_API_KEY="your_key"
# Verify
echo $ANTHROPIC_API_KEY
```

### ❌ Port 8000 or 8501 already in use
```bash
# Kill existing process
lsof -i :8000 | grep LISTEN | awk '{print $2}' | xargs kill -9
lsof -i :8501 | grep LISTEN | awk '{print $2}' | xargs kill -9
```

## 🎯 Next Steps

1. **Explore the code**: Check out individual agents in `agents/`
2. **Modify thresholds**: Edit decision thresholds in `config.py`
3. **Add more data**: Extend mock data in MCP servers
4. **Integrate database**: Replace mock data with real data
5. **Deploy**: Use Docker for production deployment

## 📚 Learn More

- **Architecture**: See `README.md` for detailed architecture
- **API Reference**: Visit http://localhost:8000/docs
- **Code Structure**: Check `loan_approval_system/` directory
- **Configuration**: Edit `loan_approval_system/config.py`

## ✨ Key Files

| File | Purpose |
|------|---------|
| `run_system.py` | Main entry point - starts everything |
| `loan_approval_system/api/main.py` | FastAPI REST server |
| `loan_approval_system/ui/streamlit_app.py` | Web interface |
| `loan_approval_system/orchestration/orchestrator.py` | Workflow engine |
| `loan_approval_system/agents/*.py` | Domain-specific agents |
| `loan_approval_system/mcp_servers/*.py` | MCP tool servers |
| `loan_approval_system/config.py` | Configuration & settings |

## 🎓 Understanding the Flow

```
User Input
    ↓
Streamlit UI ←→ FastAPI API
    ↓
LangGraph Orchestrator
    ↓
[Stage 1] Applicant Profile Agent → ApplicantDB
    ↓
[Stage 2] Financial Risk Agent → RiskRules
    ↓
[Stage 3] Loan Decision Agent → DecisionSynthesis
    ↓
[Stage 4] Compliance Agent → NotificationSystem
    ↓
Decision Output
```

## 💡 Tips

- **Fast Testing**: Use the API endpoints directly with curl/Python
- **Debugging**: Check logs in `loan_approval_system/logs/`
- **Hot Reload**: Streamlit auto-reloads on code changes
- **Mock Data**: All data is simulated (no real database required)
- **Detailed Logs**: Set `LOG_LEVEL=DEBUG` in `.env` for verbose output

## 🚀 You're All Set!

The system is now running with:
- ✅ FastAPI Server (port 8000)
- ✅ Streamlit UI (port 8501)
- ✅ 4 MCP Servers (automated)
- ✅ Complete multi-agent workflow

**Start at**: http://localhost:8501

---

**Need help?** Check the full README.md for detailed documentation!
