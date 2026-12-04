import sys
sys.path.insert(0, 'src')
from app.workflow_parser import parse_workflow
from app.visualizer import generate_bpmn_view, generate_sequence_view, generate_architecture_mermaid


def test_edge_cases_and_resilience():
    # Test with empty dictionary
    spec_empty = parse_workflow({})
    bpmn_xml = generate_bpmn_view(spec_empty)
    assert "<bpmn" in bpmn_xml.lower() or "definitions" in bpmn_xml.lower()

    seq_puml = generate_sequence_view(spec_empty)
    assert "@startuml" in seq_puml
    assert "@enduml" in seq_puml

    mermaid_flow = generate_architecture_mermaid(spec_empty)
    assert "graph" in mermaid_flow.lower() or "flowchart" in mermaid_flow.lower()

    # Test when dict is passed directly without calling parse_workflow first
    data = {
        "name": "DirectDictAgent",
        "steps": ["Step A", "Step B"],
        "actors": ["AgentA", "AgentB"],
        "interactions": [("AgentA", "AgentB", "Msg")]
    }
    assert "<bpmn" in generate_bpmn_view(data).lower() or "definitions" in generate_bpmn_view(data).lower()
    assert "@startuml" in generate_sequence_view(data)
    assert "AgentA" in generate_sequence_view(data)
    assert "flowchart" in generate_architecture_mermaid(data).lower() or "graph" in generate_architecture_mermaid(data).lower()
