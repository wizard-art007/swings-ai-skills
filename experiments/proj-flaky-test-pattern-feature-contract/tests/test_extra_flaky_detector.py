import sys
sys.path.insert(0, 'src')
from app.flaky_detector import analyze_flaky_tests, classify_flaky_pattern


def test_empty_history():
    report = analyze_flaky_tests([], None)
    assert report["flaky_count"] == 0
    assert report["flaky_tests"] == {}
    assert report["scenarios"] == []


def test_no_flaky_all_pass():
    history = [
        {"test_id": "t1", "status": "pass"},
        {"test_id": "t1", "status": "pass"},
    ]
    report = analyze_flaky_tests(history)
    assert report["flaky_count"] == 0


def test_no_flaky_all_fail():
    history = [
        {"test_id": "t1", "status": "fail"},
        {"test_id": "t1", "status": "fail"},
    ]
    report = analyze_flaky_tests(history)
    assert report["flaky_count"] == 0


def test_flaky_categories():
    runs_timing = [
        {"status": "pass"},
        {"status": "fail", "error": "Connection timed out"},
    ]
    assert classify_flaky_pattern(runs_timing) == "timing_async"

    runs_contract = [
        {"status": "pass"},
        {"status": "fail", "error": "JSON schema mismatch"},
    ]
    assert classify_flaky_pattern(runs_contract) == "contract_drift"

    runs_order = [
        {"status": "pass"},
        {"status": "fail", "error": "State cleanup error order dependency"},
    ]
    assert classify_flaky_pattern(runs_order) == "order_dependency"

    runs_intermittent = [
        {"status": "pass"},
        {"status": "fail", "error": "Assertion failure"},
    ]
    assert classify_flaky_pattern(runs_intermittent) == "intermittent_failure"
