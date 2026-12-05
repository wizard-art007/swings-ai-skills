"""Compose structural class models and architectural topologies into an integrated Markdown blueprint report."""

from typing import Any, Dict

from app.code_inspector import inspect_code_classes
from app.topology_builder import build_topology_diagram


def compose_blueprint(
    service_code: str,
    topology_text: str,
    service_name: str = "Service",
    engine: str = "plantuml",
    kind: str = "component",
    include_private: bool = False,
) -> Dict[str, Any]:
    """Compose structural class models and architectural topologies into an integrated Markdown blueprint report.

    Args:
        service_code: Python source code string defining service classes.
        topology_text: Concise description of component connections.
        service_name: Name of the service being documented. Defaults to "Service".
        engine: Diagram engine for topology ('plantuml' or 'mermaid'). Defaults to "plantuml".
        kind: Diagram kind ('component', etc.). Defaults to "component".
        include_private: Whether to include private class members in class diagram.

    Returns:
        Dict containing:
            - service_name (str)
            - class_inventory (dict): Mapping of class names to structural info.
            - class_diagram (str): PlantUML string for structural class model.
            - topology_diagram (str): Diagram source string for component topology.
            - markdown_report (str): Formatted Markdown blueprint report.
    """
    if not service_name or not isinstance(service_name, str):
        service_name = "Service"
    if service_code is None:
        service_code = ""
    if topology_text is None:
        topology_text = ""

    # Extract structural class models
    code_info = inspect_code_classes(service_code, include_private=include_private)
    class_inventory = code_info.get("classes", {})
    class_diagram = code_info.get("plantuml", "@startuml\n@enduml\n")

    # Build architectural component topology diagram
    top_info = build_topology_diagram(topology_text, engine=engine, kind=kind)
    topology_diagram = top_info.get("diagram_source", "")

    # Build integrated Markdown blueprint report
    markdown_lines = [
        f"# Architecture Blueprint: {service_name}",
        "",
        "## Component Topology",
        "",
        f"```{engine}",
        topology_diagram.strip(),
        "```",
        "",
        "## Class Structure",
        "",
        "```plantuml",
        class_diagram.strip(),
        "```",
        "",
    ]

    if class_inventory:
        markdown_lines.append("### Class Inventory")
        markdown_lines.append("")
        for cls_name, details in class_inventory.items():
            methods_str = ", ".join(details.get("methods", [])) or "none"
            attrs_str = ", ".join(details.get("attributes", [])) or "none"
            markdown_lines.append(f"- **{cls_name}**")
            markdown_lines.append(f"  - Methods: {methods_str}")
            markdown_lines.append(f"  - Attributes: {attrs_str}")
        markdown_lines.append("")

    markdown_report = "\n".join(markdown_lines)

    return {
        "service_name": service_name,
        "class_inventory": class_inventory,
        "class_diagram": class_diagram,
        "topology_diagram": topology_diagram,
        "markdown_report": markdown_report,
        "code_info": code_info,
        "topology_info": top_info,
    }
