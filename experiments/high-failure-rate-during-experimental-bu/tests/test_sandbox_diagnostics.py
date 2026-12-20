import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from sandbox_diagnostics import SandboxDiagnostics


def test_preflight_checks_pass():
    diag = SandboxDiagnostics()
    report = diag.run_preflight()
    assert isinstance(report, dict)
    assert "passed" in report
    assert "results" in report
    assert len(report["results"]) >= 2


def test_file_system_check():
    diag = SandboxDiagnostics()
    result = diag.check_file_system_permissions()
    assert result["check"] == "file_system_permissions"
    assert result["status"] in ["PASS", "FAIL"]


def test_environment_constraints_check():
    diag = SandboxDiagnostics()
    os.environ.pop("EXEC_MODE", None)
    result = diag.check_environment_constraints()
    assert result["status"] == "PASS"


def test_diagnostic_graph_generation():
    diag = SandboxDiagnostics()
    report = diag.run_preflight()
    mermaid_code = diag.generate_diagnostic_graph(report)
    assert isinstance(mermaid_code, str)
    assert "graph" in mermaid_code or "flowchart" in mermaid_code
