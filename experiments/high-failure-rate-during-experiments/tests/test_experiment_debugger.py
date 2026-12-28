import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from experiment_debugger import ExperimentDebugger

def test_validate_experiment_record_success():
    debugger = ExperimentDebugger()
    valid_record = {"id": 1, "items": [1, 2, 3], "status": "success"}
    result = debugger.validate_experiment_record(valid_record)
    assert result == valid_record

def test_validate_experiment_record_type_error():
    debugger = ExperimentDebugger()
    # Passing a boolean or non-dict should trigger AttributeError per historical learning
    with pytest.raises(AttributeError):
        debugger.validate_experiment_record(True)

def test_validate_experiment_record_missing_items():
    debugger = ExperimentDebugger()
    with pytest.raises(KeyError):
        debugger.validate_experiment_record({"id": 2})

def test_analyze_failure_conditions_mixed():
    debugger = ExperimentDebugger(threshold=0.3)
    data = [
        {"id": 1, "items": [1], "status": "success"},
        {"id": 2, "items": [2], "status": "failed", "reason": "timeout"},
        True, # malformed record
        {"id": 4, "items": [4], "status": "failed", "reason": "assertion_error"}
    ]
    analysis = debugger.analyze_failure_conditions(data)
    assert analysis["total_runs"] == 4
    assert analysis["validated_runs"] == 3
    assert analysis["failures"] == 3  # 2 failed status + 1 malformed
    assert analysis["high_failure"] is True
    assert "timeout" in analysis["failure_reasons"]
    assert "malformed_record_AttributeError" in analysis["failure_reasons"]

def test_generate_failure_workflow_mermaid():
    debugger = ExperimentDebugger(threshold=0.5)
    analysis = {
        "total_runs": 10,
        "failures": 6,
        "failure_rate": 0.6,
        "high_failure": True
    }
    mermaid_code = debugger.generate_failure_workflow_mermaid(analysis)
    assert "graph TD" in mermaid_code
    assert "ValidateInput" in mermaid_code
    assert "ExperimentFailed" in mermaid_code
