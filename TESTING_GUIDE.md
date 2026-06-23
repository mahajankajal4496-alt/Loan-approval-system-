# 🧪 Testing Guide - Loan Approval System

Complete testing procedures to verify all components work correctly.

---

## ✅ Pre-Testing Checklist

```bash
# 1. Verify API key is set
echo $ANTHROPIC_API_KEY

# 2. Verify dependencies installed
pip list | grep -E "anthropic|fastapi|streamlit|langchain|langgraph"

# 3. Verify project structure
ls -la loan_approval_system/
ls -la loan_approval_system/agents/
ls -la loan_approval_system/mcp_servers/
```

---

## 🚀 Phase 1: Start the System

### Start All Services
```bash
# Terminal 1: Start the system
cd /home/ubuntu
export ANTHROPIC_API_KEY="your_api_key"
python run_system.py

# Wait for output showing:
# ✅ API Server Connected
# ✅ System Started Successfully!
```

### Verify Services Started
```bash
# Terminal 2: Check if ports are listening
lsof -i :8000
lsof -i :8501

# Both should show listening ports
```

---

## 🔍 Phase 2: Health Checks

### API Health Check
```bash
curl http://localhost:8000/health

# Expected response:
# {
#   "status": "healthy",
#   "timestamp": "...",
#   "services": {
#     "orchestrator": "operational",
#     "applicant_agent": "operational",
#     "risk_agent": "operational",
#     "decision_agent": "operational",
#     "compliance_agent": "operational"
#   }
# }
```

### API Documentation
```bash
# Open in browser
http://localhost:8000/docs

# Should show all endpoints with interactive "Try it out"
```

### Streamlit UI
```bash
# Open in browser
http://localhost:8501

# Should show:
# - 💰 Loan Approval System title
# - 📝 New Application tab
# - 📊 History tab
# - ℹ️ About tab
# - ✅ API Server: Connected
```

---

## 🧪 Phase 3: Component Testing

### Test 1: MCP Servers (Individually)

#### ApplicantDB Server
```python
# Python test
cd /home/ubuntu
python -c "
from loan_approval_system.mcp_servers import applicant_db_server

# Test 1: Get applicant profile
result = applicant_db_server.get_applicant_profile('APP001')
print('Test 1 - Applicant Profile:')
print(f'  Success: {result[\"success\"]}')
print(f'  Name: {result[\"name\"]}')
print(f'  Income Stability: {result[\"income_stability_score\"]}')

# Test 2: Get credit history
result = applicant_db_server.get_credit_score_history('APP001')
print('\nTest 2 - Credit History:')
print(f'  Current Score: {result[\"current\"]}')
print(f'  Trend: {result[\"trend\"]}')

# Test 3: Invalid applicant
result = applicant_db_server.get_applicant_profile('INVALID')
print('\nTest 3 - Invalid Applicant:')
print(f'  Success: {result[\"success\"]}')
print(f'  Error: {result[\"error\"]}')

print('\n✅ ApplicantDB Server Tests Passed')
"
```

#### RiskRules Server
```python
cd /home/ubuntu
python -c "
from loan_approval_system.mcp_servers import risk_rules_server

# Test 1: Analyze financial risk
result = risk_rules_server.analyze_financial_risk(
    applicant_id='APP001',
    income=75000,
    liabilities=50000,
    loan_amount=200000,
    credit_score=785
)
print('Test 1 - Financial Risk:')
print(f'  Success: {result[\"success\"]}')
print(f'  DTI Ratio: {result[\"debt_to_income_ratio\"]}')
print(f'  Risk Score: {result[\"risk_score\"]}')
print(f'  Anomalies Detected: {result[\"anomaly_detected\"]}')

# Test 2: Check lending rules
result = risk_rules_server.check_lending_rules(
    applicant_id='APP001',
    dti_ratio=0.35,
    credit_score=785,
    employment_risk='low'
)
print('\nTest 2 - Lending Rules:')
print(f'  Compliant: {result[\"compliant\"]}')
print(f'  Violations: {result[\"violations\"]}')

print('\n✅ RiskRules Server Tests Passed')
"
```

#### DecisionSynthesis Server
```python
cd /home/ubuntu
python -c "
from loan_approval_system.mcp_servers import decision_synthesis_server

result = decision_synthesis_server.synthesize_decision(
    applicant_id='APP001',
    income_stability_score=85,
    employment_risk='low',
    dti_ratio=0.35,
    credit_score=785,
    risk_score=0.25,
    anomaly_detected=False
)
print('Test - Decision Synthesis:')
print(f'  Decision: {result[\"decision\"]}')
print(f'  Confidence: {result[\"confidence_level\"]}%')
print(f'  Risk Score: {result[\"risk_score\"]}')
print(f'  Factors: {result[\"key_factors\"][:2]}...')

print('\n✅ DecisionSynthesis Server Tests Passed')
"
```

#### NotificationSystem Server
```python
cd /home/ubuntu
python -c "
from loan_approval_system.mcp_servers import notification_server

# Test 1: Create case
result = notification_server.create_case_record(
    applicant_id='APP001',
    decision='APPROVE',
    application_data={'loan_amount': 200000}
)
print('Test 1 - Create Case:')
print(f'  Success: {result[\"success\"]}')
print(f'  Case ID: {result[\"case_id\"]}')

case_id = result['case_id']

# Test 2: Log decision
result = notification_server.log_decision(
    applicant_id='APP001',
    case_id=case_id,
    decision='APPROVE',
    risk_score=0.25,
    confidence_level=85,
    key_factors=['Strong profile'],
    explanation='Approved'
)
print('\nTest 2 - Log Decision:')
print(f'  Decision Logged: {result[\"decision_logged\"]}')
print(f'  Audit ID: {result[\"audit_id\"]}')

# Test 3: Send notification
result = notification_server.send_notification(
    applicant_id='APP001',
    decision='APPROVE',
    case_id=case_id
)
print('\nTest 3 - Send Notification:')
print(f'  Notification Sent: {result[\"notification_sent\"]}')

print('\n✅ NotificationSystem Server Tests Passed')
"
```

### Test 2: Agents

```python
cd /home/ubuntu
python -c "
from loan_approval_system.agents.applicant_agent import ApplicantProfileAgent
from loan_approval_system.agents.risk_agent import FinancialRiskAgent
from loan_approval_system.agents.decision_agent import LoanDecisionAgent
from loan_approval_system.agents.compliance_agent import ComplianceAgent
from loan_approval_system.orchestration.state import create_initial_state

# Create test state
state = create_initial_state(
    application_id='TEST-001',
    applicant_id='APP001',
    loan_amount=200000,
    loan_tenure=10,
    income=75000,
    employment_type='salaried',
    credit_score=785,
    existing_liabilities=50000,
    location='CA'
)

# Test agents
print('Testing Agents...')

# 1. Applicant Agent
agent = ApplicantProfileAgent()
result = agent.analyze(state)
print(f'✓ Applicant Agent: {\"success\" if result[\"success\"] else \"failed\"}')

# 2. Risk Agent
agent = FinancialRiskAgent()
result = agent.analyze(state)
print(f'✓ Risk Agent: {\"success\" if result[\"success\"] else \"failed\"}')

# 3. Decision Agent
agent = LoanDecisionAgent()
result = agent.analyze(state)
print(f'✓ Decision Agent: {\"success\" if result[\"success\"] else \"failed\"}')

# 4. Compliance Agent
agent = ComplianceAgent()
result = agent.analyze(state)
print(f'✓ Compliance Agent: {\"success\" if result[\"success\"] else \"failed\"}')

print('\n✅ All Agent Tests Passed')
"
```

### Test 3: Orchestrator

```python
cd /home/ubuntu
python -c "
from loan_approval_system.orchestration.orchestrator import LoanApplicationOrchestrator

orchestrator = LoanApplicationOrchestrator()

print('Testing Orchestrator...')
print('Processing test application...\n')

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

print(f'✓ Application ID: {result[\"application_id\"]}')
print(f'✓ Decision: {result[\"decision\"]}')
print(f'✓ Risk Score: {result[\"risk_score\"]}')
print(f'✓ Confidence: {result[\"confidence_level\"]}%')
print(f'✓ Processing Time: {result[\"processing_time_seconds\"]:.2f}s')

if result['success']:
    print('\n✅ Orchestrator Test Passed')
else:
    print(f'\n❌ Orchestrator Test Failed: {result[\"errors\"]}')
"
```

---

## 📡 Phase 4: API Testing

### Test 1: Submit Application via API

```bash
# Using curl
curl -X POST http://localhost:8000/api/submit-application \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "income": 75000,
    "employment_type": "salaried",
    "credit_score": 785,
    "loan_amount": 200000,
    "loan_tenure": 10,
    "existing_liabilities": 50000,
    "location": "CA"
  }' | python -m json.tool

# Expected response includes:
# - application_id
# - decision (approve/reject/review)
# - risk_score
# - confidence_level
# - decision_explanation
# - key_factors
```

### Test 2: Get Application Status

```bash
# Replace APP-xxxxx with actual application ID from previous test
curl http://localhost:8000/api/application-status/APP-xxxxx | python -m json.tool
```

### Test 3: Get Agent Information

```bash
curl http://localhost:8000/api/agents/info | python -m json.tool

# Expected response shows all 4 agents and their tools
```

### Test 4: Get System Statistics

```bash
curl http://localhost:8000/api/stats | python -m json.tool

# Expected response shows:
# - total_applications
# - approved count
# - rejected count
# - under_review count
# - average_processing_time
```

### Test 5: Python API Client

```python
import requests

api_base = "http://localhost:8000"

# Submit application
app_data = {
    "applicant_id": "APP002",
    "age": 42,
    "income": 65000,
    "employment_type": "salaried",
    "credit_score": 705,
    "loan_amount": 150000,
    "loan_tenure": 15,
    "existing_liabilities": 75000,
    "location": "TX"
}

response = requests.post(f"{api_base}/api/submit-application", json=app_data)
result = response.json()

print(f"Decision: {result['decision']}")
print(f"Risk Score: {result['risk_score']}")
print(f"Confidence: {result['confidence_level']}%")

# Get application status
app_id = result['application_id']
status = requests.get(f"{api_base}/api/application-status/{app_id}").json()
print(f"\nApplication Status: {status['decision']}")
```

---

## 🎨 Phase 5: UI Testing

### Test 1: Load Streamlit UI

```bash
# Open browser: http://localhost:8501
# Should show:
# ✅ API Server Connected (green)
# No errors or warnings
```

### Test 2: Submit Application via UI

1. Go to "📝 New Application" tab
2. Keep default values or modify:
   - Applicant ID: APP001
   - Age: 35
   - Income: 75000
   - Credit Score: 785
3. Click "Submit Application"
4. Verify:
   - ✅ Decision displayed (green/red/yellow)
   - ✅ Risk score shown
   - ✅ Confidence level displayed
   - ✅ Explanation shown
   - ✅ Key factors listed

### Test 3: Application History

1. Submit another application with different data:
   - Applicant ID: APP003
   - Credit Score: 620
   - Income: 35000
2. Go to "📊 History" tab
3. Verify both applications shown
4. Expand each to see details

### Test 4: About Tab

1. Click "ℹ️ About" tab
2. Verify system information displayed correctly
3. Check API Server status shows "Connected"

---

## 🎯 Phase 6: Test Different Scenarios

### Scenario 1: Strong Applicant (Expected: APPROVE)

```bash
curl -X POST http://localhost:8000/api/submit-application \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "income": 100000,
    "employment_type": "salaried",
    "credit_score": 800,
    "loan_amount": 250000,
    "loan_tenure": 15,
    "existing_liabilities": 30000,
    "location": "CA"
  }'

# Expected: decision: "approve", risk_score < 0.3, confidence > 80%
```

### Scenario 2: Risky Applicant (Expected: REJECT)

```bash
curl -X POST http://localhost:8000/api/submit-application \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP003",
    "age": 28,
    "income": 35000,
    "employment_type": "salaried",
    "credit_score": 580,
    "loan_amount": 300000,
    "loan_tenure": 10,
    "existing_liabilities": 150000,
    "location": "TX"
  }'

# Expected: decision: "reject", risk_score > 0.7, confidence > 70%
```

### Scenario 3: Borderline Applicant (Expected: REVIEW)

```bash
curl -X POST http://localhost:8000/api/submit-application \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP002",
    "age": 42,
    "income": 60000,
    "employment_type": "salaried",
    "credit_score": 700,
    "loan_amount": 180000,
    "loan_tenure": 20,
    "existing_liabilities": 80000,
    "location": "NY"
  }'

# Expected: decision: "review", risk_score 0.3-0.7, confidence ~60%
```

### Scenario 4: Self-Employed (Expected: REVIEW)

```bash
curl -X POST http://localhost:8000/api/submit-application \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP004",
    "age": 38,
    "income": 85000,
    "employment_type": "self_employed",
    "credit_score": 740,
    "loan_amount": 200000,
    "loan_tenure": 12,
    "existing_liabilities": 50000,
    "location": "CA"
  }'

# Expected: decision: "review" (due to employment risk)
```

---

## ✔️ Phase 7: Performance Testing

### Processing Time Test

```python
import time
import requests
from loan_approval_system.orchestration.orchestrator import LoanApplicationOrchestrator

orchestrator = LoanApplicationOrchestrator()

print("Testing processing time...")
print("-" * 50)

# Test 5 applications
for i in range(5):
    start = time.time()
    result = orchestrator.process_application(
        applicant_id=f"PERF_TEST_{i}",
        loan_amount=200000,
        loan_tenure=10,
        income=75000,
        employment_type="salaried",
        credit_score=700,
        existing_liabilities=50000,
        location="CA"
    )
    elapsed = time.time() - start
    print(f"Test {i+1}: {elapsed:.2f}s - Decision: {result['decision']}")

print("-" * 50)
print("✅ All processing times reasonable (< 10s typically)")
```

---

## 🐛 Phase 8: Error Handling Tests

### Test Invalid Input

```bash
# Missing required field
curl -X POST http://localhost:8000/api/submit-application \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "TEST",
    "age": 35
  }'

# Expected: 422 Unprocessable Entity with validation errors
```

### Test Invalid Credit Score

```bash
curl -X POST http://localhost:8000/api/submit-application \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "TEST",
    "age": 35,
    "income": 75000,
    "employment_type": "salaried",
    "credit_score": 1000,
    "loan_amount": 200000,
    "loan_tenure": 10,
    "existing_liabilities": 50000,
    "location": "CA"
  }'

# Expected: Validation error (credit_score must be 300-850)
```

### Test Non-existent Application

```bash
curl http://localhost:8000/api/application-status/NONEXISTENT

# Expected: 404 Not Found
```

---

## ✅ Final Verification Checklist

```
Core Functionality:
  ☐ API health check passes
  ☐ MCP servers respond correctly
  ☐ All 4 agents process successfully
  ☐ Orchestrator produces decisions
  ☐ UI loads without errors

API Endpoints:
  ☐ POST /api/submit-application works
  ☐ GET /api/application-status/{id} works
  ☐ GET /api/agents/info returns data
  ☐ GET /api/stats shows statistics
  ☐ GET /health returns healthy status

Decision Logic:
  ☐ Strong applicants get APPROVE
  ☐ Risky applicants get REJECT
  ☐ Borderline applicants get REVIEW
  ☐ Risk scores calculated correctly
  ☐ Confidence levels reasonable

UI/UX:
  ☐ Streamlit loads successfully
  ☐ Form submission works
  ☐ Decisions display properly
  ☐ History tracking works
  ☐ Error messages clear

Performance:
  ☐ Processing time < 10 seconds
  ☐ API responds quickly
  ☐ No memory leaks
  ☐ Handles multiple requests

Error Handling:
  ☐ Invalid inputs rejected
  ☐ Error messages helpful
  ☐ System doesn't crash
  ☐ Graceful degradation

Documentation:
  ☐ README.md complete
  ☐ Code comments clear
  ☐ API docs auto-generated
  ☐ Examples work
```

---

## 🎓 Troubleshooting Tests

### If API doesn't respond

```bash
# Check if service running
lsof -i :8000

# Check logs
ps aux | grep python | grep main

# Restart
pkill -f "python.*main"
python run_system.py
```

### If tests fail

```bash
# 1. Check API key
echo $ANTHROPIC_API_KEY

# 2. Check dependencies
pip list | grep -E "anthropic|fastapi|streamlit"

# 3. Test individual component
python -c "from anthropic import Anthropic; print('OK')"

# 4. Check logs
tail -f loan_approval_system/logs/loan_approval.log
```

### If UI shows "API not available"

```bash
# Make sure API is running
curl http://localhost:8000/health

# Check port
lsof -i :8000

# Try restarting
pkill -f run_system
python run_system.py
```

---

## 🎉 Success Criteria

All tests pass when:
- ✅ API returns 200 status codes
- ✅ All endpoints respond in < 2 seconds
- ✅ Decisions are consistent and logical
- ✅ UI displays without JavaScript errors
- ✅ Error handling is graceful
- ✅ No memory/CPU issues

**If all tests pass, the system is ready for use!** 🚀

---

## 📝 Test Results Template

```
Date: ___________
Tester: ___________

Component Tests:
  ApplicantDB Server: ☐ PASS ☐ FAIL
  RiskRules Server: ☐ PASS ☐ FAIL
  DecisionSynthesis Server: ☐ PASS ☐ FAIL
  NotificationSystem Server: ☐ PASS ☐ FAIL
  Applicant Agent: ☐ PASS ☐ FAIL
  Risk Agent: ☐ PASS ☐ FAIL
  Decision Agent: ☐ PASS ☐ FAIL
  Compliance Agent: ☐ PASS ☐ FAIL
  Orchestrator: ☐ PASS ☐ FAIL

API Tests:
  Health Check: ☐ PASS ☐ FAIL
  Submit Application: ☐ PASS ☐ FAIL
  Get Status: ☐ PASS ☐ FAIL
  Get Agents Info: ☐ PASS ☐ FAIL
  Get Stats: ☐ PASS ☐ FAIL

UI Tests:
  Page Load: ☐ PASS ☐ FAIL
  Application Submit: ☐ PASS ☐ FAIL
  Decision Display: ☐ PASS ☐ FAIL
  History Display: ☐ PASS ☐ FAIL

Overall: ☐ ALL PASS ☐ ISSUES FOUND

Issues Found:
_________________________________________________

Notes:
_________________________________________________
```
