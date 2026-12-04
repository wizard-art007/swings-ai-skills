import sys
sys.path.insert(0, 'src')
from app.workflow_parser import parse_workflow
from app.visualizer import generate_bpmn_view, generate_sequence_view, generate_architecture_mermaid

def test_generate_visual_representations():
    data = {
        "name": "CustomerSupportAgent",
        "pattern": "router",
        "steps": [
            "User submits inquiry",
            "Classifier routes inquiry",
            "Specialist generates response",
            "User receives answer"
        ],
        "actors": ["User", "Classifier", "Specialist"],
        "interactions": [
            ("User", "Classifier", "Submit inquiry"),
            ("Classifier", "Specialist", "Route ticket"),
            ("Specialist", "User", "Deliver answer")
        ]
    }
    spec = parse_workflow(data)
    bpmn_xml = generate_bpmn_view(spec)
    assert "<bpmn" in bpmn_xml.lower() or "definitions" in bpmn_xml.lower()

    seq_puml = generate_sequence_view(spec)
    assert "@startuml" in seq_puml
    assert "Classifier" in seq_puml
    assert "@enduml" in seq_puml

    mermaid_flow = generate_architecture_mermaid(spec)
    assert "graph" in mermaid_flow.lower() or "flowchart" in mermaid_flow.lower()