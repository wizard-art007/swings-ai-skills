import sys
import pytest
sys.path.insert(0, 'src')
from app.flake_analyzer import analyze_flaky_agent_runs

def test_analyze_flaky_runs_empty():
    result = analyze_flaky_agent_runs([])
    assert "flaky_detected" in result
    assert result["flaky_detected"] is False
    assert "plantuml_sequence" in result
    assert "@startuml" in result["plantuml_sequence"]

def test_analyze_flaky_runs_none():
    result = analyze_flaky_agent_runs(None)
    assert result["flaky_detected"] is False
    assert "@startuml" in result["plantuml_sequence"]

def test_analyze_flaky_runs_string_input():
    log_str = "FAIL test_runner: error 500\nPASS test_runner: ok"
    result = analyze_flaky_agent_runs(log_str)
    assert result["flaky_detected"] is True
    assert "@startuml" in result["plantuml_sequence"]

def test_analyze_flaky_runs_all_passing():
    logs = [
        "PASS test_memory: 50ms",
        "PASS test_memory: 45ms"
    ]
    result = analyze_flaky_agent_runs(logs)
    assert result["flaky_detected"] is False
    assert "@startuml" in result["plantuml_sequence"]
