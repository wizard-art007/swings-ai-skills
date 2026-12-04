import base64
import json
import zlib
from pathlib import Path
from typing import Any, Dict, Union

from app.workflow_parser import parse_workflow, WorkflowSpec
from app.visualizer import (
    generate_bpmn_view,
    generate_sequence_view,
    generate_architecture_mermaid,
)

try:
    from vendor.agents365_ai_drawio_skill.diagram_helper import build_kroki_url
except ImportError:
    build_kroki_url = None

try:
    from vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper import get_kroki_url
except ImportError:
    get_kroki_url = None


def _encode_kroki_fallback(source: str) -> str:
    compressed = zlib.compress(source.encode("utf-8"))
    return base64.urlsafe_b64encode(compressed).decode("utf-8")


def make_kroki_url(
    diagram_source: str,
    diagram_type: str,
    output_format: str = "svg",
    base_url: str = "https://kroki.io",
) -> str:
    """
    Construct Kroki GET URL with compressed diagram payload.
    """
    base = base_url.rstrip("/")
    if build_kroki_url is not None:
        try:
            url = build_kroki_url(diagram_source, diagram_type, output_format, base)
            if isinstance(url, str) and url.startswith("http"):
                return url
        except Exception:
            pass

    if get_kroki_url is not None:
        try:
            url = get_kroki_url(diagram_source, diagram_type, output_format, base)
            if isinstance(url, str) and url.startswith("http"):
                return url
        except Exception:
            pass

    encoded = _encode_kroki_fallback(diagram_source)
    return f"{base}/{diagram_type}/{output_format}/{encoded}"


def _ensure_spec(data: Any) -> WorkflowSpec:
    if isinstance(data, WorkflowSpec):
        return data
    if isinstance(data, dict):
        return parse_workflow(data)
    return parse_workflow({})


def compile_blueprint(workflow_data: Any, output_dir: Union[str, Path]) -> Dict[str, Any]:
    """
    Export unified workflow documentation bundle with diagram assets and Kroki preview links.
    """
    spec = _ensure_spec(workflow_data)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    bpmn_content = generate_bpmn_view(spec)
    sequence_content = generate_sequence_view(spec)
    mermaid_content = generate_architecture_mermaid(spec)

    (output_path / "process.bpmn").write_text(bpmn_content, encoding="utf-8")
    (output_path / "interactions.puml").write_text(sequence_content, encoding="utf-8")
    (output_path / "architecture.mmd").write_text(mermaid_content, encoding="utf-8")

    kroki_urls = {
        "mermaid": make_kroki_url(mermaid_content, "mermaid", "svg"),
        "plantuml": make_kroki_url(sequence_content, "plantuml", "svg"),
        "bpmn": make_kroki_url(bpmn_content, "bpmn", "svg"),
    }

    formatted_interactions = []
    if spec.interactions:
        for item in spec.interactions:
            if isinstance(item, (tuple, list)):
                formatted_interactions.append([str(x) for x in item])
            else:
                formatted_interactions.append(str(item))

    manifest: Dict[str, Any] = {
        "name": spec.name or "AI Workflow",
        "pattern": spec.pattern or "custom",
        "steps": [str(s) for s in spec.steps] if spec.steps else [],
        "actors": [str(a) for a in spec.actors] if spec.actors else [],
        "interactions": formatted_interactions,
        "assets": {
            "bpmn": "process.bpmn",
            "plantuml": "interactions.puml",
            "mermaid": "architecture.mmd",
        },
        "kroki_urls": kroki_urls,
    }

    manifest_path = output_path / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    return manifest
