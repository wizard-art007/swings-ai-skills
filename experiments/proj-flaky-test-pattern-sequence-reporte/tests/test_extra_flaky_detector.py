import sys
sys.path.insert(0, 'src')
from app.flaky_detector import detect_flaky_patterns

def test_empty_history():
    report = detect_flaky_patterns([])
    assert report["flaky_tests"] == {}
    assert report["total_flaky"] == 0
    assert report["total_tests"] == 0
    assert report["flaky_rate"] == 0.0

def test_inconsistent_commit_pattern():
    history = [
        {"test_id": "test_payment", "outcome": "pass", "attempt": 1, "commit_id": "c1"},
        {"test_id": "test_payment", "outcome": "fail", "attempt": 1, "commit_id": "c2"},
    ]
    report = detect_flaky_patterns(history)
    assert "test_payment" in report["flaky_tests"]
    assert report["flaky_tests"]["test_payment"]["pattern"] == "inconsistent_commit"
    assert report["total_flaky"] == 1
    assert report["flaky_rate"] == 1.0

def test_consistent_pass_and_fail():
    history = [
        {"test_id": "test_pass", "outcome": "pass", "attempt": 1, "commit_id": "c1"},
        {"test_id": "test_pass", "outcome": "pass", "attempt": 1, "commit_id": "c2"},
        {"test_id": "test_fail", "outcome": "fail", "attempt": 1, "commit_id": "c1"},
        {"test_id": "test_fail", "outcome": "fail", "attempt": 1, "commit_id": "c2"},
    ]
    report = detect_flaky_patterns(history)
    assert len(report["flaky_tests"]) == 0
    assert report["total_flaky"] == 0
    assert report["total_tests"] == 2
