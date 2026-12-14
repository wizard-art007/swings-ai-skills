import sys
sys.path.insert(0, 'src')
from app.assertion_evaluator import evaluate_payload_assertions

def test_evaluate_payload_assertions():
    cases = [
        {"id": "TC1", "field": "age", "value": 0, "expected_status": 200, "actual_status": 200},
        {"id": "TC2", "field": "age", "value": -1, "expected_status": 400, "actual_status": 400}
    ]
    summary = evaluate_payload_assertions(cases)
    assert summary["total"] == 2
    assert summary["passed"] == 2
    assert summary["failed"] == 0