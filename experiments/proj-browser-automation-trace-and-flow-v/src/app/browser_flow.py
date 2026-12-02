"""
Browser Automation Trace and Flow Visualizer - Milestone 1 Parser, Milestone 2 Generator, & Milestone 3 Exporter
Parses browser automation test step descriptions into a structured flow specification,
converts structured browser steps into Mermaid and PlantUML diagrams, and provides
an execution bundle export containing spec, diagram source, and Kroki URL.
"""

from vendor.leonxlnx_taste_skill.taste_diagram import description_to_mermaid, render_via_kroki as taste_render_kroki
from vendor.seleniumbase_seleniumbase.skill_diagram import text_to_diagram


def parse_browser_steps(description: str) -> dict:
    """
    Parse a test description string into a structured flow specification.
    Splits by periods or newlines, cleans up each step, and returns a dict with 'steps'.
    """
    if not isinstance(description, str):
        return {"steps": []}
    
    # Split description into raw parts based on periods or newlines
    raw_parts = []
    for line in description.split('\n'):
        for part in line.split('.'):
            stripped = part.strip()
            if stripped:
                raw_parts.append(stripped)
                
    steps = []
    for idx, part in enumerate(raw_parts, start=1):
        steps.append({
            "id": idx,
            "action": part
        })
        
    return {
        "steps": steps
    }


def _extract_step_actions(spec: dict) -> list:
    """
    Extract a list of action strings from a structured flow specification.
    Handles both dict-based steps (with 'action' key) and plain string steps.
    """
    if not isinstance(spec, dict):
        return []
    
    steps = spec.get('steps', [])
    if not isinstance(steps, list):
        return []
    
    actions = []
    for step in steps:
        if isinstance(step, dict):
            action = step.get('action', '')
            if isinstance(action, str) and action.strip():
                actions.append(action.strip())
        elif isinstance(step, str) and step.strip():
            actions.append(step.strip())
            
    return actions


def generate_browser_diagram(spec: dict, format: str = 'mermaid') -> str:
    """
    Convert structured browser steps into a diagram source string.
    
    Args:
        spec: A structured flow specification dict with a 'steps' key.
        format: The diagram format ('mermaid' or 'plantuml').
        
    Returns:
        A string containing the diagram source code.
    """
    actions = _extract_step_actions(spec)
    
    if not actions:
        return ""
    
    # Build a single descriptive string from all steps
    description = " -> ".join(actions)
    
    if format == 'mermaid':
        # Use the Taste Skill tool to generate a Mermaid diagram from the description
        try:
            diagram = description_to_mermaid(description)
        except Exception:
            # Fallback to SeleniumBase skill diagram tool
            try:
                diagram = text_to_diagram(description)
            except Exception:
                # Final fallback: manually construct a simple Mermaid flowchart
                diagram = "graph TD\n"
                for i, action in enumerate(actions):
                    node_id = f"S{i+1}"
                    label = action.replace('"', "'")
                    diagram += f"  {node_id}[\"{label}\"]\n"
                    if i < len(actions) - 1:
                        next_id = f"S{i+2}"
                        diagram += f"  {node_id} --> {next_id}\n"
        return diagram
    
    elif format == 'plantuml':
        # Build a PlantUML activity diagram manually since the skill tools
        # primarily produce Mermaid. We construct a valid PlantUML sequence/activity diagram.
        lines = ["@startuml"]
        lines.append("start")
        for action in actions:
            # Escape any characters that might break PlantUML syntax
            safe_action = action.replace('"', "'")
            lines.append(f':{safe_action};')
        lines.append("stop")
        lines.append("@enduml")
        return "\n".join(lines)
    
    else:
        # Default to mermaid for unknown formats
        return generate_browser_diagram(spec, format='mermaid')


def export_test_bundle(description: str) -> dict:
    """
    Provide a complete pipeline that packages browser test specifications,
    encoded diagram source, and an encoded Kroki URL into an execution bundle.
    
    Args:
        description: A string description of the browser test steps.
        
    Returns:
        A dict containing 'spec', 'mermaid_source', and 'kroki_url'.
    """
    # 1. Parse description into structured flow specification
    spec = parse_browser_steps(description)
    
    # 2. Generate Mermaid diagram source from the specification
    mermaid_source = generate_browser_diagram(spec, format='mermaid')
    
    # 3. Generate Kroki URL using the vendor render function
    kroki_url = ""
    if mermaid_source:
        try:
            kroki_url = taste_render_kroki(mermaid_source, format='svg')
        except Exception:
            try:
                from vendor.seleniumbase_seleniumbase.skill_diagram import render_via_kroki as sb_render_kroki
                kroki_url = sb_render_kroki(mermaid_source, diagram_type='mermaid', format_type='svg')
            except Exception:
                kroki_url = ""
                
    return {
        "spec": spec,
        "mermaid_source": mermaid_source,
        "kroki_url": kroki_url
    }

