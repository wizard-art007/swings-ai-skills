import sys
sys.path.insert(0, 'src')
from app.sequence_builder import generate_sequence_diagram

def test_generate_sequence_diagram():
    interactions = [
        {"from": "Client", "to": "API", "message": "GET /user"},
        {"from": "API", "to": "DB", "message": "SELECT *"}
    ]
    puml = generate_sequence_diagram(interactions, title="User Fetch")
    assert "@startuml" in puml
    assert "Client" in puml
    assert "API" in puml
    assert "DB" in puml
