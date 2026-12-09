import sys
sys.path.insert(0, 'src')

from app.workflow_auditor import generate_sdlc_audit_report

def test_generate_sdlc_audit_report():
    workflow_result = {
        "status": "completed",
        "title": "User Authentication",
        "stages": {
            "requirements": "Done: user auth specs",
            "design": "Done: schema architecture"
        },
        "steps_trace": [
            {"step": "requirements", "action": "drafted specs", "status": "ok"},
            {"step": "design", "action": "composed architecture", "status": "ok"}
        ],
        "token_usage": {"total_tokens": 120, "max_tokens": 1000}
    }
    audit = generate_sdlc_audit_report(workflow_result)
    assert audit["workflow_title"] == "User Authentication"
    assert audit["status"] == "completed"
    assert "trace_summary" in audit
    assert audit["token_usage"]["total_tokens"] == 120
    assert "audit_timestamp" in audit
