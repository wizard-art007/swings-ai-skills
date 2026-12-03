import sys
sys.path.insert(0, 'src')
from app.auditor import audit_release

def test_audit_release():
    diff_text = "diff --git a/api.json b/api.json\n+ {\"status\": \"active\"}"
    feature_text = "Feature: Release\nScenario: Check status\n* match actual == {'status': 'active'}"
    report = audit_release(diff_text, feature_text)
    assert "passed" in report or "status" in report
