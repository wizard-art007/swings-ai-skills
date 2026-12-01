import sys
sys.path.insert(0, 'src')
from app.flaky_sequence_reporter import generate_flaky_sequence_diagram

def test_extra_retry_pass_diagram():
    flaky_report = {
        "flaky_tests": {"test_payment": {"pattern": "retry_pass", "attempts": 3}},
        "total_flaky": 1
    }
    puml = generate_flaky_sequence_diagram(flaky_report, title="Payment Flaky Flow")
    assert "@startuml" in puml
    assert "Payment Flaky Flow" in puml
    assert "test_payment" in puml
    assert "FAIL" in puml
    assert "PASS" in puml

def test_extra_inconsistent_commit_diagram():
    flaky_report = {
        "flaky_tests": {"test_login": {"pattern": "inconsistent_commit"}},
        "total_flaky": 1
    }
    puml = generate_flaky_sequence_diagram(flaky_report, title="Commit Inconsistency")
    assert "@startuml" in puml
    assert "test_login" in puml
    assert "Commit A" in puml

def test_extra_empty_report():
    puml = generate_flaky_sequence_diagram({})
    assert "@startuml" in puml
    assert "TestSuite" in puml
    assert "No flaky tests detected" in puml
