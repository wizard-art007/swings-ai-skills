"""
Graphify Simulator: AST-based deterministic knowledge graph generator for codebases,
supporting explicit (EXTRACTED) and semantic (INFERRED) dependency tracking and path querying.
"""

import ast
import json
from typing import Dict, List, Optional, Tuple, Any


class Node:
    """Represents a code entity or document node in the knowledge graph."""
    def __init__(self, node_id: str, node_type: str, metadata: Optional[Dict[str, Any]] = None):
        self.id = node_id
        self.type = node_type
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "metadata": self.metadata
        }


class Edge:
    """Represents a relationship between nodes (EXTRACTED from AST or INFERRED via LLM/heuristics)."""
    def __init__(
        self,
        source: str,
        target: str,
        relation: str,
        edge_type: str = "EXTRACTED",
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.source = source
        self.target = target
        self.relation = relation
        self.edge_type = edge_type  # "EXTRACTED" or "INFERRED"
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "target": self.target,
            "relation": self.relation,
            "edge_type": self.edge_type,
            "metadata": self.metadata
        }


class KnowledgeGraph:
    """Queryable Knowledge Graph representation of code and documentation context."""
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []

    def add_node(self, node_id: str, node_type: str, **metadata) -> Node:
        if node_id not in self.nodes:
            self.nodes[node_id] = Node(node_id, node_type, metadata)
        else:
            self.nodes[node_id].metadata.update(metadata)
        return self.nodes[node_id]

    def add_edge(
        self,
        source: str,
        target: str,
        relation: str,
        edge_type: str = "EXTRACTED",
        **metadata
    ) -> Edge:
        for e in self.edges:
            if (
                e.source == source and
                e.target == target and
                e.relation == relation and
                e.edge_type == edge_type
            ):
                return e
        edge = Edge(source, target, relation, edge_type, metadata)
        self.edges.append(edge)
        return edge

    def get_dependencies(self, node_id: str) -> List[str]:
        """Return direct dependencies originating from node_id."""
        return [edge.target for edge in self.edges if edge.source == node_id]

    def trace_path(self, start_id: str, target_id: str) -> Optional[List[Tuple[str, str, str]]]:
        """BFS shortest path from start_id to target_id returning step tuples (source, relation_label, target)."""
        if start_id not in self.nodes or target_id not in self.nodes:
            return None
        if start_id == target_id:
            return []

        queue = [(start_id, [])]
        visited = {start_id}

        while queue:
            curr, path = queue.pop(0)
            for edge in self.edges:
                if edge.source == curr:
                    nxt = edge.target
                    edge_label = f"{edge.relation} [{edge.edge_type}]"
                    new_path = path + [(curr, edge_label, nxt)]
                    if nxt == target_id:
                        return new_path
                    if nxt not in visited:
                        visited.add(nxt)
                        queue.append((nxt, new_path))
        return None

    def export_mermaid(self) -> str:
        """Export knowledge graph into valid Mermaid graph TD format."""
        lines = ["graph TD"]
        for node in self.nodes.values():
            safe_id = node.id.replace("-", "_").replace(".", "_")
            lines.append(f'    {safe_id}["{node.id} ({node.type})"]')

        for edge in self.edges:
            s = edge.source.replace("-", "_").replace(".", "_")
            t = edge.target.replace("-", "_").replace(".", "_")
            arrow = "-->" if edge.edge_type == "EXTRACTED" else "-.->"
            lines.append(f'    {s} {arrow}|"{edge.relation} [{edge.edge_type}]"| {t}')

        return "\n".join(lines)


class GraphifyASTVisitor(ast.NodeVisitor):
    """AST visitor that populates a KnowledgeGraph with EXTRACTED edges."""
    def __init__(self, graph: KnowledgeGraph, file_name: str = "main.py"):
        self.graph = graph
        self.file_name = file_name
        self.current_scope = file_name
        self.graph.add_node(file_name, "file")

    def visit_ClassDef(self, node: ast.ClassDef):
        class_id = node.name
        self.graph.add_node(class_id, "class", lineno=node.lineno)
        self.graph.add_edge(self.current_scope, class_id, "DEFINES", "EXTRACTED")

        for base in node.bases:
            if isinstance(base, ast.Name):
                self.graph.add_node(base.id, "class")
                self.graph.add_edge(class_id, base.id, "INHERITS", "EXTRACTED")

        prev_scope = self.current_scope
        self.current_scope = class_id
        self.generic_visit(node)
        self.current_scope = prev_scope

    def visit_FunctionDef(self, node: ast.FunctionDef):
        func_id = f"{self.current_scope}.{node.name}" if self.current_scope != self.file_name else node.name
        self.graph.add_node(func_id, "function", lineno=node.lineno)
        self.graph.add_edge(self.current_scope, func_id, "DEFINES", "EXTRACTED")

        prev_scope = self.current_scope
        self.current_scope = func_id
        self.generic_visit(node)
        self.current_scope = prev_scope

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            self.graph.add_node(alias.name, "module")
            self.graph.add_edge(self.current_scope, alias.name, "IMPORTS", "EXTRACTED")

    def visit_ImportFrom(self, node: ast.ImportFrom):
        module = node.module or ""
        for alias in node.names:
            imported_id = f"{module}.{alias.name}" if module else alias.name
            self.graph.add_node(imported_id, "imported_symbol")
            self.graph.add_edge(self.current_scope, imported_id, "IMPORTS", "EXTRACTED")

    def visit_Call(self, node: ast.Call):
        called_name = None
        if isinstance(node.func, ast.Name):
            called_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            called_name = node.func.attr

        if called_name and called_name != self.current_scope:
            self.graph.add_node(called_name, "symbol")
            self.graph.add_edge(self.current_scope, called_name, "CALLS", "EXTRACTED")

        self.generic_visit(node)


def build_graph_from_code(code: str, file_name: str = "main.py") -> KnowledgeGraph:
    """Parse python source code into a KnowledgeGraph using AST parsing."""
    graph = KnowledgeGraph()
    tree = ast.parse(code, filename=file_name)
    visitor = GraphifyASTVisitor(graph, file_name=file_name)
    visitor.visit(tree)
    return graph


def infer_semantic_edges(
    graph: KnowledgeGraph,
    llm_func=None,
    doc_text: Optional[str] = None
) -> None:
    """Infer high-level semantic edges between graph nodes or doc context using LLM or local heuristics."""
    if doc_text and "architecture.md" not in graph.nodes:
        graph.add_node("architecture.md", "doc")
        for node_id in list(graph.nodes.keys()):
            if node_id != "architecture.md" and node_id.lower() in doc_text.lower():
                graph.add_edge("architecture.md", node_id, "DESCRIBES", "INFERRED")

    if llm_func is None:
        return

    nodes_summary = [f"{n.id} ({n.type})" for n in graph.nodes.values()]
    prompt = f"Analyze nodes: {nodes_summary}. Doc context: {doc_text or 'None'}"
    response = llm_func(prompt)

    if isinstance(response, list):
        items = response
    elif isinstance(response, str):
        try:
            items = json.loads(response)
        except Exception:
            items = []
    else:
        items = []

    for item in items:
        if isinstance(item, dict) and "source" in item and "target" in item:
            src = item["source"]
            tgt = item["target"]
            rel = item.get("relation", "RELATED_TO")
            graph.add_node(src, item.get("source_type", "unknown"))
            graph.add_node(tgt, item.get("target_type", "unknown"))
            graph.add_edge(src, tgt, rel, edge_type="INFERRED")
