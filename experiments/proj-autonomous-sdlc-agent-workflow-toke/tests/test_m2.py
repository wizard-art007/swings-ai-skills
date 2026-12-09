import sys
sys.path.insert(0, 'src')

from app.sdlc_orchestrator import run_budgeted_workflow

def dummy_llm(prompt):
    return f"Response for: {prompt[:30]}"

def test_run_budgeted_workflow_success():
    task_spec = {
        "title": "User Authentication",
        "description": "Implement basic JWT auth endpoints.",
        "stages": ["requirements", "design", "implementation"]
    }
    result = run_budgeted_workflow(task_spec, dummy_llm, max_tokens=1000)
    assert result["status"] == "completed"
    assert "stages" in result
    assert len(result["stages"]) == 3
    assert "steps_trace" in result
    assert len(result["steps_trace"]) >= 3

def test_run_budgeted_workflow_budget_exceeded():
    task_spec = {
        "title": "Massive Feature",
        "description": "Huge prompt " * 200,
        "stages": ["full_rebuild"]
    }
    result = run_budgeted_workflow(task_spec, dummy_llm, max_tokens=10)
    assert result["status"] == "budget_exceeded"
    assert result["stages"] == {}
