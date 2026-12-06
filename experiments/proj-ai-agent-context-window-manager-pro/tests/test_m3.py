import sys
sys.path.insert(0, 'src')
from app.orchestrator import plan_agent_execution

def test_plan_agent_execution():
    user_request = "Audit test suite and generate fix recommendations"
    history = [
        "Step 1: Scanned workspace files",
        "Step 2: Found 3 failing test cases in auth service",
        "Step 3: Extracted stack trace logs"
    ]
    plan = plan_agent_execution(user_request, history, max_tokens=1000, model="gpt-4")
    assert plan["assigned_agent"] is not None
    assert "context_summary" in plan
    assert "within_budget" in plan
    assert plan["within_budget"] is True
    assert "budget_remaining" in plan
