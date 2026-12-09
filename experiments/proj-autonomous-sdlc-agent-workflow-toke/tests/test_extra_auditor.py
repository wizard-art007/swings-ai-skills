import sys
sys.path.insert(0, 'src')

from app.workflow_auditor import (
    generate_sdlc_audit_report,
    generate_workflow_diagram,
    render_workflow_diagram,
)


def test_empty_input_handling():
    audit = generate_sdlc_audit_report(None)
    assert audit["workflow_title"] == "Untitled Workflow"
    assert audit["status"] == "unknown"
    assert "trace_summary" in audit
    assert "token_usage" in audit
    assert "audit_timestamp" in audit


def test_custom_workflow_title_and_trace():
    workflow_result = {
        "workflow_title": "Payment Gateway Integration",
        "status": "completed",
        "stages": {"specs": "done", "code": "done"},
        "steps_trace": [
            {"step": "specs", "action": "drafted specs", "status": "ok"},
            {"step": "code", "action": "implemented payment logic", "status": "ok"},
        ],
        "token_usage": {"total_tokens": 450, "max_tokens": 2000},
    }
    audit = generate_sdlc_audit_report(workflow_result)
    assert audit["workflow_title"] == "Payment Gateway Integration"
    assert audit["token_usage"]["total_tokens"] == 450
    assert audit["status"] == "completed"

    diagram = generate_workflow_diagram(workflow_result)
    assert "sequenceDiagram" in diagram
    assert "Payment Gateway Integration" in diagram
