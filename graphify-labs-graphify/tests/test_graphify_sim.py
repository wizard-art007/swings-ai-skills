import sys
import json
import pytest

sys.path.insert(0, 'scripts')

from graphify_sim import (
    KnowledgeGraph,
    build_graph_from_code,
    infer_semantic_edges,
    Node,
    Edge
)


def test_ast_parsing_extracted_edges():
    code = """
import os
from math import sqrt

class BaseService:
    def execute(self):
        pass

class UserService(BaseService):
    def process(self):
        res = sqrt(16)
        self.execute()
"""
    graph = build_graph_from_code(code, "service.py")

    assert "service.py" in graph.nodes
    assert "BaseService" in graph.nodes
    assert "UserService" in graph.nodes
    assert "os" in graph.nodes
    assert "math.sqrt" in graph.nodes or "sqrt" in graph.nodes

    extracted_edges = [e for e in graph.edges if e.edge_type == "EXTRACTED"]
    assert len(extracted_edges) > 0

    relations = {(e.source, e.relation, e.target) for e in extracted_edges}
    assert ("UserService", "INHERITS", "BaseService") in relations
    assert ("service.py", "IMPORTS", "os") in relations


def test_infer_semantic_edges_with_mock_llm():
    code = """
def authenticate_user():
    pass
"""
    graph = build_graph_from_code(code, "auth.py")

    def mock_llm(prompt: str) -> str:
        return json.dumps([
            {
                "source": "auth_spec.pdf",
                "source_type": "doc",
                "target": "authenticate_user",
                "target_type": "function",
                "relation": "SPECIFIES"
            }
        ])

    infer_semantic_edges(graph, llm_func=mock_llm, doc_text="Specification for user authentication.")

    assert "auth_spec.pdf" in graph.nodes
    inferred_edges = [e for e in graph.edges if e.edge_type == "INFERRED"]
    assert len(inferred_edges) >= 1

    spec_edge = next(e for e in inferred_edges if e.source == "auth_spec.pdf")
    assert spec_edge.target == "authenticate_user"
    assert spec_edge.relation == "SPECIFIES"


def test_trace_path_and_dependencies():
    graph = KnowledgeGraph()
    graph.add_node("component_a", "file")
    graph.add_node("component_b", "class")
    graph.add_node("component_c", "function")

    graph.add_edge("component_a", "component_b", "CONTAINS", "EXTRACTED")
    graph.add_edge("component_b", "component_c", "CALLS", "EXTRACTED")

    deps = graph.get_dependencies("component_a")
    assert deps == ["component_b"]

    path = graph.trace_path("component_a", "component_c")
    assert path is not None
    assert len(path) == 2
    assert path[0] == ("component_a", "CONTAINS [EXTRACTED]", "component_b")
    assert path[1] == ("component_b", "CALLS [EXTRACTED]", "component_c")


def test_mermaid_export_format():
    graph = KnowledgeGraph()
    graph.add_node("NodeA", "class")
    graph.add_node("NodeB", "function")
    graph.add_edge("NodeA", "NodeB", "USES", "EXTRACTED")
    graph.add_edge("NodeB", "NodeA", "CALLBACK", "INFERRED")

    mermaid_out = graph.export_mermaid()
    assert mermaid_out.startswith("graph TD")
    assert 'NodeA["NodeA (class)"]' in mermaid_out
    assert 'NodeB["NodeB (function)"]' in mermaid_out
    assert 'NodeA -->|"USES [EXTRACTED]"| NodeB' in mermaid_out
    assert 'NodeB -.->|"CALLBACK [INFERRED]"| NodeA' in mermaid_out


def test_unreachable_path():
    graph = KnowledgeGraph()
    graph.add_node("X", "file")
    graph.add_node("Y", "file")

    path = graph.trace_path("X", "Y")
    assert path is None
