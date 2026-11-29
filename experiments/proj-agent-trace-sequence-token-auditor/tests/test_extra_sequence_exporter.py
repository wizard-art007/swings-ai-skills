import sys
sys.path.insert(0, 'src')
from app.sequence_exporter import export_trace_sequence


def test_export_trace_sequence_empty():
    puml = export_trace_sequence([])
    assert "@startuml" in puml
    assert "@enduml" in puml


def test_export_trace_sequence_none():
    puml = export_trace_sequence(None)
    assert "@startuml" in puml
    assert "@enduml" in puml


def test_export_trace_sequence_tuples():
    interactions = [("AgentA", "AgentB", "Hello World")]
    puml = export_trace_sequence(interactions, title="Tuple Test", autonumber=True)
    assert "@startuml" in puml
    assert "AgentA" in puml
    assert "AgentB" in puml
    assert "Hello World" in puml
    assert "@enduml" in puml


def test_export_trace_sequence_missing_keys():
    interactions = [{"sender": "Client", "receiver": "Server"}]
    puml = export_trace_sequence(interactions)
    assert "@startuml" in puml
    assert "Client" in puml
    assert "Server" in puml
    assert "@enduml" in puml
