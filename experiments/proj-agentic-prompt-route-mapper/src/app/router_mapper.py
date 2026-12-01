from typing import List, Dict, Any, Union
from vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper import parse_text_description, to_mermaid

def extract_routes(routes: List[str]) -> Dict[str, Any]:
    """
    Extract routing nodes and edges from a list of route definitions.

    Each route in routes is expected to be in a format like 'source: destination'
    or a descriptive string. Validates object attributes and data types carefully
    against expected interfaces before parsing.
    """
    nodes = set()
    edges = []

    if not routes:
        return {"nodes": [], "edges": []}

    formatted_descriptions = []
    for route in routes:
        if not isinstance(route, str):
            continue
        if ":" in route:
            parts = [p.strip() for p in route.split(":", 1)]
            if len(parts) == 2 and parts[0] and parts[1]:
                src, dest = parts[0], parts[1]
                nodes.add(src)
                nodes.add(dest)
                formatted_descriptions.append(f"{src} -> {dest}")
        else:
            cleaned = route.strip()
            if cleaned:
                nodes.add(cleaned)
                formatted_descriptions.append(cleaned)

    if formatted_descriptions:
        combined_desc = "; ".join(formatted_descriptions)
        parsed_spec = parse_text_description(combined_desc)
        if isinstance(parsed_spec, dict):
            parsed_nodes = parsed_spec.get("nodes", [])
            if isinstance(parsed_nodes, list):
                for node in parsed_nodes:
                    if isinstance(node, str):
                        nodes.add(node)
                    elif isinstance(node, dict) and "id" in node:
                        nodes.add(str(node["id"]))
            parsed_edges = parsed_spec.get("edges", [])
            if isinstance(parsed_edges, list):
                for edge in parsed_edges:
                    if isinstance(edge, dict):
                        edges.append(edge)

    return {
        "nodes": list(nodes),
        "edges": edges
    }

def generate_map(routes: List[str]) -> str:
    """
    Generate Mermaid flowchart markup from a list of route definitions.
    """
    extracted = extract_routes(routes)
    # Build graph spec for to_mermaid
    graph_spec = {
        "nodes": [{"id": n} for n in extracted.get("nodes", [])],
        "edges": extracted.get("edges", [])
    }
    # If edges are empty but descriptions were simple, fallback to constructing edges from node pairs or let to_mermaid handle graph_spec
    if not graph_spec["edges"] and len(graph_spec["nodes"]) >= 2:
        # Construct linear/simple edges if needed or rely on parse_text_description result
        pass

    # Let's also check if we can directly use parse_text_description + to_mermaid for safety
    formatted_descriptions = []
    for route in routes:
        if isinstance(route, str):
            if ":" in route:
                parts = [p.strip() for p in route.split(":", 1)]
                if len(parts) == 2 and parts[0] and parts[1]:
                    formatted_descriptions.append(f"{parts[0]} -> {parts[1]}")
            else:
                if route.strip():
                    formatted_descriptions.append(route.strip())

    combined_desc = "; ".join(formatted_descriptions) if formatted_descriptions else ""
    spec = parse_text_description(combined_desc)
    mermaid_out = to_mermaid(spec, style="default", direction="TD")
    return mermaid_out
