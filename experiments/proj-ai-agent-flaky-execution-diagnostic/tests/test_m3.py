import sys
import pytest
sys.path.insert(0, 'src')
from app.report_generator import generate_diagnostic_report

def test_generate_diagnostic_report():
    trace = [
        "Step 1: Agent dispatched call to remote tool",
        "Step 2: Remote tool returned intermittent 503 error"
    ]
    logs = [
        "FAIL test_tool: HTTP 503 Service Unavailable",
        "PASS test_tool: HTTP 200 OK",
        "FAIL test_tool: HTTP 503 Service Unavailable"
    ]
    report = generate_diagnostic_report(trace, logs)
    assert "summary" in report
    assert "markdown" in report
    assert "# Agent Flaky Execution Diagnostic Report" in report["markdown"]
    assert "@startuml" in report["markdown"]
