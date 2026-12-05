"""Build component architecture diagrams across PlantUML and Mermaid engines from concise connection descriptions."""

import re
from typing import Any, Dict

from vendor.tt_a1i_archify.archify_helper import generate_diagram


def _count_connections(topology: str) -> int:
    """Count the number of connection lines in a topology description.

    A connection line is one that contains an arrow (->, -->, =>, ==>, ~>).
    """
    if not topology or not isinstance(topology, str) or not topology.strip():
        return 0

    count = 0
    for line in topology.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("//"):
            continue
        if re.search(r'->|-->|=>|==>|~>', stripped):
            count += 1
    return count


def build_topology_diagram(
    topology: str,
    engine: str = "plantuml",
    kind: str = "component",
) -> Dict[str, Any]:
    """Build component architecture diagrams across PlantUML and Mermaid engines.

    Args:
        topology: Concise connection descriptions (e.g. "ServiceA -> ServiceB").
        engine: Target engine, either 'plantuml' or 'mermaid'.
        kind: Diagram kind, e.g. 'component' or 'sequence'.

    Returns:
        Dict with keys: engine, kind, connections_count, connection_count,
        diagram_source, diagram, topology_diagram, and engine-specific keys.
    """
    if not isinstance(topology, str):
        topology = str(topology) if topology is not None else ""

    engine_str = (engine or "plantuml").lower()
    kind_str = kind or "component"

    conn_count = _count_connections(topology)

    try:
        diagram_source = generate_diagram(topology, engine=engine_str, kind=kind_str)
    except Exception:
        if engine_str == "mermaid":
            diagram_source = f"graph TD\n{topology}\n"
        else:
            diagram_source = f"@startuml\n{topology}\n@enduml\n"

    result = {
        "engine": engine_str,
        "kind": kind_str,
        "connections_count": conn_count,
        "connection_count": conn_count,
        "diagram_source": diagram_source,
        "diagram": diagram_source,
        "topology_diagram": diagram_source,
    }

    if engine_str == "mermaid":
        result["mermaid"] = diagram_source
    else:
        result["plantuml"] = diagram_source

    return result
