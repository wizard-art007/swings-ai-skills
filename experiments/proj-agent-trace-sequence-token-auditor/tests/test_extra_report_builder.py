import sys
sys.path.insert(0, 'src')
from app.report_builder import build_audit_report


def test_build_audit_report_empty():
    report = build_audit_report({})
    assert "# Agent Audit: Trace Audit" in report
    assert "Token Estimate" in report
    assert "@startuml" in report


def test_build_audit_report_none():
    report = build_audit_report(None)
    assert "# Agent Audit: Trace Audit" in report
    assert "Token Estimate" in report
    assert "@startuml" in report
