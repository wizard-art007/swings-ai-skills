import sys
import pytest
sys.path.insert(0, 'src')
from app.flake_analyzer import analyze_flaky_agent_runs

def test_analyze_flaky_agent_runs():
    logs = [
        "FAIL test_agent_memory: socket reset by peer",
        "PASS test_agent_memory: execution completed in 100ms",
        "FAIL test_agent_memory: socket reset by peer"
    ]
    result = analyze_flaky_agent_runs(logs)
    assert "flaky_detected" in result
    assert result["flaky_detected"] is True
    assert "plantuml_sequence" in result
    assert "@startuml" in result["plantuml_sequence"]
