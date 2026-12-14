import sys
sys.path.insert(0, 'src')
from app.suite_reporter import generate_suite_diagram
from app.assertion_evaluator import evaluate_payload_assertions


def test_suite_reporter_empty():
    puml = generate_suite_diagram([], "Empty Run")
    assert "@startuml" in puml
    assert "@enduml" in puml
    assert "Empty Run" in puml


def test_suite_reporter_dict_eval_summary():
    eval_res = evaluate_payload_assertions([
        {"id": "T1", "actual": 0, "expected": 0, "action": "Zero test"},
        {"id": "T2", "actual": 1, "expected": 2, "action": "Mismatch test"}
    ])
    puml = generate_suite_diagram(eval_res, "Evaluation Summary")
    assert "@startuml" in puml
    assert "@enduml" in puml
    assert "Evaluation Summary" in puml


def test_suite_reporter_defensive_inputs():
    puml = generate_suite_diagram(None, None)
    assert "@startuml" in puml
    assert "@enduml" in puml
