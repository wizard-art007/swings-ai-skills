import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from flaky_test_detector import detect_flaky_patterns


def test_detect_flaky_patterns_retry_and_stable():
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


def test_detect_flaky_patterns_intermittent():
    history = [
        {"test_id": "test_search_api", "outcome": "passed", "run_id": 201},
        {"test_id": "test_search_api", "outcome": "failed", "run_id": 202},
        {"test_id": "test_search_api", "outcome": "passed", "run_id": 203},
    ]
    results = detect_flaky_patterns(history)
    assert "test_search_api" in results
    assert results["test_search_api"]["is_flaky"] is True
    assert results["test_search_api"]["pattern"] == "intermittent"


def test_detect_flaky_patterns_empty_history():
    assert detect_flaky_patterns([]) == {}
    assert detect_flaky_patterns(None) == {}
