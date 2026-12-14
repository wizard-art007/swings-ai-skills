import sys
sys.path.insert(0, 'src')
from app.suite_reporter import generate_suite_diagram

def test_generate_suite_diagram():
    results = [
        {"id": "TC1", "passed": True, "action": "Submit age=0"},
        {"id": "TC2", "passed": False, "action": "Submit age=-1"}
    ]
    puml = generate_suite_diagram(results, "Boundary Test Run")
    assert "@startuml" in puml
    assert "@enduml" in puml
    assert "Boundary Test Run" in puml