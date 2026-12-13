import sys
sys.path.insert(0, "scripts")

from flaky_test_detector import detect_flaky_patterns, summarize, _normalize_status


def test_flaky_test_pattern_detector():
    history = [
        {"test_name": "test_user_auth", "status": "passed", "attempt": 1, "run_id": 101},
        {"test_name": "test_user_auth", "status": "failed", "attempt": 1, "run_id": 102},
        {"test_name": "test_user_auth", "status": "passed", "attempt": 2, "run_id": 102},
        {"test_name": "test_payment_gate", "status": "passed", "attempt": 1, "run_id": 101},
        {"test_name": "test_payment_gate", "status": "passed", "attempt": 1, "run_id": 102},
    ]
    results = detect_flaky_patterns(history)
    assert "test_user_auth" in results
    assert results["test_user_auth"]["is_flaky"] is True
    assert results["test_user_auth"]["pattern"] in ("retry_passed", "intermittent")
    assert results.get("test_payment_gate", {}).get("is_flaky", False) is False


def test_intermittent_pattern():
    history = [
        {"test_id": "test_db", "outcome": "passed", "commit_id": "c1"},
        {"test_id": "test_db", "outcome": "failed", "commit_id": "c2"},
    ]
    results = detect_flaky_patterns(history)
    assert "test_db" in results
    assert results["test_db"]["is_flaky"] is True
    assert results["test_db"]["pattern"] == "intermittent"


def test_normalize_status_and_summarize():
    assert _normalize_status("PASS") == "passed"
    assert _normalize_status("failure") == "failed"
    assert _normalize_status(True) == "passed"

    history = [
        {"name": "test_1", "result": "passed", "run_id": 1},
    ]
    results = detect_flaky_patterns(history)
    summary = summarize(results)
    assert summary["total_tests"] == 1
    assert summary["flaky_tests"] == 0
    assert summary["flaky_rate"] == 0.0
