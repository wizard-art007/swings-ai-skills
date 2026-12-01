import sys
sys.path.insert(0, 'src')
from app.sequence_exporter import export_trace_sequence

def test_export_trace_sequence():
    interactions = [
        {"sender": "User", "receiver": "Orchestrator", "text": "Trigger Test Suite"},
        {"sender": "Orchestrator", "receiver": "Runner", "text": "Run integration tests"}
    ]
    puml = export_trace_sequence(interactions, title="Test Execution Sequence")
    assert "@startuml" in puml
    assert "Orchestrator" in puml
    assert "Runner" in puml
    assert "@enduml" in puml
