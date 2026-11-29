import sys
sys.path.insert(0, 'src')
from app.flaky_sequence_reporter import generate_flaky_sequence_diagram

def test_generate_flaky_sequence_diagram():
    flaky_report = {
        "flaky_tests": {"test_auth": {"pattern": "retry_pass", "attempts": 2}},
        "total_flaky": 1
    }
    puml = generate_flaky_sequence_diagram(flaky_report, title="Flaky Test Sequence")
    assert "@startuml" in puml
    assert "Flaky Test Sequence" in puml
    assert "test_auth" in puml