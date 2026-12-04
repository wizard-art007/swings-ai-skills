import sys
import pytest
sys.path.insert(0, 'src')
from app.report_generator import generate_diagnostic_report


def test_generate_diagnostic_report_basic():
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
    assert isinstance(report, dict)
    assert "summary" in report
    assert "markdown" in report
    assert "# Agent Flaky Execution Diagnostic Report" in report["markdown"]
    assert "@startuml" in report["markdown"]
    assert "@enduml" in report["markdown"]


def test_generate_diagnostic_report_edge_cases():
    # Empty inputs
    report_empty = generate_diagnostic_report([], [])
    assert "summary" in report_empty
    assert "markdown" in report_empty
    assert "# Agent Flaky Execution Diagnostic Report" in report_empty["markdown"]
    assert "@startuml" in report_empty["markdown"]

    # None inputs
    report_none = generate_diagnostic_report(None, None)
    assert "summary" in report_none
    assert "markdown" in report_none
    assert "@startuml" in report_none["markdown"]

    # String inputs
    report_str = generate_diagnostic_report("Single trace step", "PASS test_demo: OK")
    assert report_str["summary"] != ""
    assert "@startuml" in report_str["markdown"]
