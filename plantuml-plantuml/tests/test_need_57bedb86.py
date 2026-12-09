from captools import load_tool

def test_flaky_test_pattern_detector(tmp_path):
    m = load_tool('*', 'flaky_test_detector')
    history = [
        {"test_name": "test_user_auth", "status": "passed", "attempt": 1, "run_id": 101},
        {"test_name": "test_user_auth", "status": "failed", "attempt": 1, "run_id": 102},
        {"test_name": "test_user_auth", "status": "passed", "attempt": 2, "run_id": 102},
        {"test_name": "test_payment_gate", "status": "passed", "attempt": 1, "run_id": 101},
        {"test_name": "test_payment_gate", "status": "passed", "attempt": 1, "run_id": 102},
    ]
    results = m.detect_flaky_patterns(history)
    assert "test_user_auth" in results
    assert results["test_user_auth"]["is_flaky"] is True
    assert results["test_user_auth"]["pattern"] in ("retry_passed", "intermittent")
    assert results.get("test_payment_gate", {}).get("is_flaky", False) is False
