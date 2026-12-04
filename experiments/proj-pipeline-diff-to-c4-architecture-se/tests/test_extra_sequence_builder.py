import sys
sys.path.insert(0, 'src')
from app.sequence_builder import generate_sequence_diagram

def test_sequence_builder_edge_cases():
    # Empty interactions
    puml_empty = generate_sequence_diagram([], title="Empty Test")
    assert "@startuml" in puml_empty
    assert "Empty Test" in puml_empty

    # Malformed interactions
    puml_malformed = generate_sequence_diagram([{"invalid": "data"}], title="Malformed")
    assert "@startuml" in puml_malformed

    # Standard interaction
    interactions = [
        {"from": "User", "to": "Web", "message": "Click Login"},
        {"from": "Web", "to": "Auth", "message": "Verify Token"}
    ]
    puml = generate_sequence_diagram(interactions, title="Auth Flow")
    assert "@startuml" in puml
    assert "User" in puml
    assert "Web" in puml
    assert "Auth" in puml
    assert "Click Login" in puml
    assert "@enduml" in puml
