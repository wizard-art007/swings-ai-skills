import sys
sys.path.insert(0, 'src')
from app.assertion_evaluator import evaluate_payload_assertions


def test_evaluate_assertions_edge_cases():
    # Empty input
    empty_summary = evaluate_payload_assertions([])
    assert empty_summary["total"] == 0
    assert empty_summary["passed"] == 0
    assert empty_summary["failed"] == 0

    # None input
    none_summary = evaluate_payload_assertions(None)
    assert none_summary["total"] == 0

    # Mixed pass and fail
    cases = [
        {"id": "TC1", "actual_status": 200, "expected_status": 200},
        {"id": "TC2", "actual_status": 500, "expected_status": 200},
        {"id": "TC3", "actual_status": 400, "expected_status": 400},
    ]
    summary = evaluate_payload_assertions(cases)
    assert summary["total"] == 3
    assert summary["passed"] == 2
    assert summary["failed"] == 1
