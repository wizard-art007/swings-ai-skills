import sys
sys.path.insert(0, 'src')
from app.triage_reporter import generate_flaky_triage_report

def test_generate_flaky_triage_report():
    flaky_info = {
        "flaky_tests": {"test_auth": {"flake_rate": 0.33, "pattern": "intermittent_failure"}},
        "contract_drift": True
    }
    report = generate_flaky_triage_report("AuthService", flaky_info)
    assert "sequence" in report
    assert "@startuml" in report["sequence"]
    assert "AuthService" in report["sequence"]
    assert "intermittent_failure" in report["markdown"]
    assert report["has_contract_drift"] is True
