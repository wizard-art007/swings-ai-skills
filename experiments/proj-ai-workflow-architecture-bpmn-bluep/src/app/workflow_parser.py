from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Any, Optional

try:
    from vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper import build_pattern_spec
except ImportError:
    build_pattern_spec = None


@dataclass
class WorkflowSpec:
    name: str
    pattern: str
    steps: List[str] = field(default_factory=list)
    actors: List[str] = field(default_factory=list)
    interactions: List[Tuple[str, str, str]] = field(default_factory=list)
    pattern_spec: Dict[str, Any] = field(default_factory=dict)
    raw_data: Dict[str, Any] = field(default_factory=dict)


def parse_workflow(data: Any) -> WorkflowSpec:
    """
    Parses structured workflow input dictionary into a canonical WorkflowSpec object.
    """
    if not isinstance(data, dict):
        data = {}

    name = str(data.get("name", "Untitled Workflow"))
    pattern = str(data.get("pattern", "general"))
    steps = [str(s) for s in data.get("steps", [])] if isinstance(data.get("steps"), (list, tuple)) else []
    actors = [str(a) for a in data.get("actors", [])] if isinstance(data.get("actors"), (list, tuple)) else []

    raw_interactions = data.get("interactions", [])
    interactions: List[Tuple[str, str, str]] = []
    if isinstance(raw_interactions, (list, tuple)):
        for item in raw_interactions:
            if isinstance(item, (list, tuple)) and len(item) >= 3:
                interactions.append((str(item[0]), str(item[1]), str(item[2])))

    pattern_spec: Optional[Dict[str, Any]] = None
    if build_pattern_spec is not None:
        try:
            pattern_spec = build_pattern_spec(pattern, data)
        except Exception:
            try:
                pattern_spec = build_pattern_spec(pattern)
            except Exception:
                pattern_spec = None

    if not isinstance(pattern_spec, dict):
        pattern_spec = {}

    # Ensure canonical nodes/edges exist if vendor helper did not supply them
    if "nodes" not in pattern_spec and "edges" not in pattern_spec:
        nodes = []
        edges = []
        for idx, step in enumerate(steps):
            nodes.append({"id": f"step_{idx+1}", "label": step})
        for actor in actors:
            if not any(n["id"] == actor for n in nodes):
                nodes.append({"id": actor, "label": actor})
        for src, dst, label in interactions:
            edges.append({"from": src, "to": dst, "label": label})
        pattern_spec = {
            "pattern": pattern,
            "nodes": nodes,
            "edges": edges,
        }

    return WorkflowSpec(
        name=name,
        pattern=pattern,
        steps=steps,
        actors=actors,
        interactions=interactions,
        pattern_spec=pattern_spec,
        raw_data=data,
    )
