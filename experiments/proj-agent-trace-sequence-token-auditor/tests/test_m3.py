import sys
sys.path.insert(0, 'src')
from app.report_builder import build_audit_report

def test_build_audit_report():
    trace_payload = {
        "title": "Pipeline Flake Audit",
        "model": "gpt-4",
        "messages": [
            {"role": "user", "content": "Inspect test run logs"},
            {"role": "assistant", "content": "Completed log inspection"}
        ],
        "interactions": [
            {"sender": "Auditor", "receiver": "LogParser", "text": "Fetch log output"},
            {"sender": "LogParser", "receiver": "Auditor", "text": "Return parsed steps"}
        ]
    }
    report = build_audit_report(trace_payload)
    assert "# Agent Audit: Pipeline Flake Audit" in report
    assert "Token Estimate" in report
    assert "@startuml" in report
    assert "LogParser" in report
