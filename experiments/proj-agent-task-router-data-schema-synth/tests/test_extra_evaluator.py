import sys
sys.path.insert(0, 'src')
from app.evaluator import evaluate_agent_workflow


def test_evaluate_agent_workflow_edge_cases():
    # Empty prompt edge case
    res_empty = evaluate_agent_workflow("", {"key": "val"}, {"key": "#string"})
    assert "routed_agent" in res_empty
    assert res_empty["routed_agent"] == "default_agent"
    assert "erd_schema" in res_empty
    assert res_empty["passed"] is True

    # None inputs defensive handling
    res_none = evaluate_agent_workflow(None, None, None)
    assert res_none["passed"] is False
    assert res_none["routed_agent"] == "default_agent"
    assert "erd_schema" in res_none

    # Mismatch contract pattern
    sample_output = {"id": 123}
    pattern = {"id": "#string"}  # Expecting string, got int
    res_mismatch = evaluate_agent_workflow("Build analytics dashboard", sample_output, pattern)
    assert res_mismatch["passed"] is False
    assert "routed_agent" in res_mismatch
    assert "erd_schema" in res_mismatch
