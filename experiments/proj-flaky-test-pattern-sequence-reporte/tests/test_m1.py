import sys
sys.path.insert(0, 'src')
from app.flaky_detector import detect_flaky_patterns

def test_detect_flaky_patterns():
    history = [
        {"test_id": "test_auth", "outcome": "fail", "attempt": 1, "commit_id": "c1"},
        {"test_id": "test_auth", "outcome": "pass", "attempt": 2, "commit_id": "c1"},
        {"test_id": "test_db", "outcome": "pass", "attempt": 1, "commit_id": "c1"}
    ]
    report = detect_flaky_patterns(history)
    assert "test_auth" in report["flaky_tests"]
    assert report["flaky_tests"]["test_auth"]["pattern"] == "retry_pass"
    assert report["total_flaky"] == 1