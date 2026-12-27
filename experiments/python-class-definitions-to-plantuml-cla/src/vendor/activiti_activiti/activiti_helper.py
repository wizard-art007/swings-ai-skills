"""
Activiti Workflow Diagram Helper

Turns text descriptions of Activiti BPMN workflows into diagram source code
(Mermaid or PlantUML) and renders them via Kroki API.
"""

import re
import sys
from typing import List, Tuple, Optional
import requests


def sanitize_id(name: str) -> str:
    """Sanitizes text to be a valid diagram node ID."""
    clean = re.sub(r'[^a-zA-Z0-9]', '_', name)
    clean = re.sub(r'_+', '_', clean).strip('_')
    if not clean or clean[0].isdigit():
        clean = f"node_{clean}"
    return clean


def format_mermaid_node(raw_name: str) -> str:
    """Formats a node definition for Mermaid flowchart based on Activiti BPMN conventions."""
    node_id = sanitize_id(raw_name)
    lower = raw_name.lower()
    
    if "start" in lower:
        return f'{node_id}(("{raw_name}"))'
    elif "end" in lower:
        return f'{node_id}(("{raw_name}"))'
    elif "gateway" in lower or "?" in lower or "decision" in lower:
        return f'{node_id}{{"{raw_name}"}}'
    else:
        return f'{node_id}["{raw_name}"]'


def parse_description(description: str) -> List[Tuple[str, str, Optional[str]]]:
    """
    Parses a text description into workflow transitions: list of (src, dst, edge_label).
    """
    if not description or not description.strip():
        raise ValueError("Description cannot be empty")

    lines = [line.strip() for line in description.strip().splitlines() if line.strip()]
    transitions = []

    for line in lines:
        if "->" in line:
            parts = [p.strip() for p in line.split("->") if p.strip()]
            for i in range(len(parts) - 1):
                src = parts[i]
                dst = parts[i + 1]
                edge_label = None
                
                # Check for edge label in brackets like [Yes] TargetNode
                match = re.match(r'^\[(.*?)\]\s*(.*)$', dst)
                if match:
                    edge_label = match.group(1).strip()
                    dst = match.group(2).strip()
                
                transitions.append((src, dst, edge_label))
        elif "," in line:
            parts = [p.strip() for p in line.split(",") if p.strip()]
            for i in range(len(parts) - 1):
                transitions.append((parts[i], parts[i + 1], None))

    if not transitions:
        items = [line.lstrip("-*1234567890. ").strip() for line in lines if line.strip()]
        if len(items) == 1 and ";" in items[0]:
            items = [s.strip() for s in items[0].split(";") if s.strip()]
        
        for i in range(len(items) - 1):
            transitions.append((items[i], items[i + 1], None))

    return transitions


def generate_diagram_source(description: str, diagram_format: str = "mermaid") -> str:
    """
    Generates diagram source code (Mermaid or PlantUML) from text description.
    """
    diagram_format = diagram_format.lower()
    if diagram_format not in ("mermaid", "plantuml"):
        raise ValueError(f"Unsupported diagram format: '{diagram_format}'. Supported formats: 'mermaid', 'plantuml'")

    transitions = parse_description(description)
    if not transitions:
        raise ValueError("Could not parse any workflow transitions from description")

    nodes = {}
    for src, dst, _ in transitions:
        if src not in nodes:
            nodes[src] = sanitize_id(src)
        if dst not in nodes:
            nodes[dst] = sanitize_id(dst)

    if diagram_format == "mermaid":
        lines = ["graph TD"]
        for raw_name in nodes:
            lines.append(f"    {format_mermaid_node(raw_name)}")
        for src, dst, edge_label in transitions:
            src_id = nodes[src]
            dst_id = nodes[dst]
            if edge_label:
                lines.append(f"    {src_id} -->|{edge_label}| {dst_id}")
            else:
                lines.append(f"    {src_id} --> {dst_id}")
        return "\n".join(lines)
    else:
        lines = ["@startuml"]
        for src, dst, edge_label in transitions:
            if edge_label:
                lines.append(f'"{src}" --> "{dst}" : {edge_label}')
            else:
                lines.append(f'"{src}" --> "{dst}"')
        lines.append("@enduml")
        return "\n".join(lines)


def render_diagram(diagram_source: str, diagram_format: str = "mermaid", output_format: str = "svg", kroki_url: str = "https://kroki.io") -> bytes:
    """
    Renders diagram source via Kroki API into SVG/PNG bytes without saving to disk.
    """
    if not diagram_source or not diagram_source.strip():
        raise ValueError("Diagram source cannot be empty")

    diagram_format = diagram_format.lower()
    output_format = output_format.lower()
    endpoint = f"{kroki_url.rstrip('/')}/{diagram_format}/{output_format}"

    headers = {"Content-Type": "text/plain; charset=utf-8"}
    response = requests.post(endpoint, data=diagram_source.encode("utf-8"), headers=headers, timeout=10)
    response.raise_for_status()
    return response.content
