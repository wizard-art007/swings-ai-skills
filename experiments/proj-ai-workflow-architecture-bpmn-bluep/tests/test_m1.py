import sys
sys.path.insert(0, 'src')
from app.workflow_parser import parse_workflow, WorkflowSpec

def test_parse_workflow_and_build_pattern():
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
    assert isinstance(spec, WorkflowSpec)
    assert spec.name == "CustomerSupportAgent"
    assert len(spec.steps) == 4
    assert spec.pattern == "router"
    assert spec.pattern_spec is not None
    assert "nodes" in spec.pattern_spec or "edges" in spec.pattern_spec