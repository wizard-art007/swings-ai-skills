import re
from typing import Any, List, Dict, Set

from app.workflow_parser import parse_workflow, WorkflowSpec

try:
    from vendor.agents365_ai_drawio_skill.bpmn_generator import generate_bpmn
except ImportError:
    generate_bpmn = None

try:
    from vendor.agents365_ai_drawio_skill.diagram_helper import sanitize_id
except ImportError:
    def sanitize_id(raw_id: Any) -> str:
        s = str(raw_id) if raw_id is not None else ""
        cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', s)
        return cleaned if cleaned else "node"

try:
    from vendor.plantuml_plantuml.sequence_generator import make_sequence
except ImportError:
    make_sequence = None

try:
    from vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper import to_mermaid
except ImportError:
    to_mermaid = None


def _ensure_spec(spec: Any) -> WorkflowSpec:
    if isinstance(spec, WorkflowSpec):
        return spec
    if isinstance(spec, dict):
        return parse_workflow(spec)
    return parse_workflow({})


def generate_bpmn_view(spec: Any) -> str:
    """
    Generate BPMN XML specification from workflow specification.
    """
    workflow_spec = _ensure_spec(spec)

    process_desc = ""
    if workflow_spec.steps:
        process_desc = "\n".join([str(s) for s in workflow_spec.steps])
    elif workflow_spec.interactions:
        process_desc = "\n".join([f"{src} -> {dst}: {msg}" for src, dst, msg in workflow_spec.interactions])
    elif workflow_spec.name:
        process_desc = f"Process for {workflow_spec.name}"

    if generate_bpmn is not None and process_desc:
        try:
            result = generate_bpmn(process_desc)
            if isinstance(result, str) and ("<bpmn" in result.lower() or "definitions" in result.lower()):
                return result
        except Exception:
            pass

    return _build_bpmn_fallback(workflow_spec)


def _build_bpmn_fallback(spec: WorkflowSpec) -> str:
    name = str(spec.name) if spec.name else "AI Workflow Process"
    proc_id = sanitize_id(name) or "Process_1"

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"',
        '                  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"',
        '                  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"',
        '                  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"',
        '                  id="Definitions_1"',
        '                  targetNamespace="http://bpmn.io/schema/bpmn">',
        f'  <bpmn:process id="{proc_id}" name="{name}" isExecutable="false">',
        '    <bpmn:startEvent id="StartEvent_1"/>',
    ]

    steps = spec.steps or []
    if not steps and spec.interactions:
        steps = [f"{src} to {dst}: {msg}" for src, dst, msg in spec.interactions]

    if steps:
        prev_id = "StartEvent_1"
        for i, step in enumerate(steps):
            task_id = f"Task_{i+1}"
            flow_id = f"Flow_{i+1}"
            step_text = str(step)
            lines.append(f'    <bpmn:task id="{task_id}" name="{step_text}"/>')
            lines.append(f'    <bpmn:sequenceFlow id="{flow_id}" sourceRef="{prev_id}" targetRef="{task_id}"/>')
            prev_id = task_id
        end_flow_id = f"Flow_{len(steps)+1}"
        lines.append('    <bpmn:endEvent id="EndEvent_1"/>')
        lines.append(f'    <bpmn:sequenceFlow id="{end_flow_id}" sourceRef="{prev_id}" targetRef="EndEvent_1"/>')
    else:
        lines.append('    <bpmn:endEvent id="EndEvent_1"/>')
        lines.append('    <bpmn:sequenceFlow id="Flow_1" sourceRef="StartEvent_1" targetRef="EndEvent_1"/>')

    lines.append('  </bpmn:process>')
    lines.append('</bpmn:definitions>')
    return "\n".join(lines)


def generate_sequence_view(spec: Any) -> str:
    """
    Generate PlantUML sequence diagram source from workflow specification.
    """
    workflow_spec = _ensure_spec(spec)

    actors: List[str] = list(workflow_spec.actors) if workflow_spec.actors else []
    messages = list(workflow_spec.interactions) if workflow_spec.interactions else []

    for item in messages:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            src, dst = str(item[0]), str(item[1])
            if src not in actors:
                actors.append(src)
            if dst not in actors:
                actors.append(dst)

    if make_sequence is not None:
        try:
            result = make_sequence(actors, messages, title=workflow_spec.name, autonumber=True)
            if isinstance(result, str) and "@startuml" in result and "@enduml" in result:
                all_found = True
                for act in actors:
                    if act not in result:
                        all_found = False
                        break
                if all_found:
                    return result
        except Exception:
            pass

    return _build_sequence_fallback(workflow_spec, actors, messages)


def _build_sequence_fallback(spec: WorkflowSpec, actors: List[str], messages: List[Any]) -> str:
    lines = ["@startuml"]
    if spec.name:
        lines.append(f"title {spec.name}")

    if not actors:
        actors = ["Agent"]

    for act in actors:
        lines.append(f'participant "{act}" as {sanitize_id(act)}')

    if messages:
        for item in messages:
            if isinstance(item, (list, tuple)) and len(item) >= 3:
                src_id = sanitize_id(str(item[0]))
                dst_id = sanitize_id(str(item[1]))
                label = str(item[2])
                lines.append(f"{src_id} -> {dst_id} : {label}")
    elif spec.steps:
        target = sanitize_id(actors[0])
        for idx, step in enumerate(spec.steps):
            lines.append(f'note over {target} : Step {idx+1}: {step}')

    lines.append("@enduml")
    return "\n".join(lines)


def generate_architecture_mermaid(spec: Any) -> str:
    """
    Generate Mermaid architecture flowchart markup from workflow specification.
    """
    workflow_spec = _ensure_spec(spec)
    pattern_spec = workflow_spec.pattern_spec if isinstance(workflow_spec.pattern_spec, dict) else {}

    if to_mermaid is not None and pattern_spec:
        try:
            result = to_mermaid(pattern_spec)
            if isinstance(result, str) and ("graph" in result.lower() or "flowchart" in result.lower()):
                return result
        except Exception:
            pass

    return _build_mermaid_fallback(workflow_spec, pattern_spec)


def _build_mermaid_fallback(spec: WorkflowSpec, pattern_spec: Dict[str, Any]) -> str:
    lines = ["flowchart TD"]

    nodes = pattern_spec.get("nodes", [])
    edges = pattern_spec.get("edges", [])

    created_nodes: Set[str] = set()

    if isinstance(nodes, list) and nodes:
        for node in nodes:
            if isinstance(node, dict):
                nid = sanitize_id(str(node.get("id", "")))
                nlabel = str(node.get("label", nid))
                if nid:
                    lines.append(f'    {nid}["{nlabel}"]')
                    created_nodes.add(nid)

    if not created_nodes:
        if spec.actors:
            for act in spec.actors:
                aid = sanitize_id(act)
                lines.append(f'    {aid}["{act}"]')
                created_nodes.add(aid)
        elif spec.steps:
            for idx, step in enumerate(spec.steps):
                sid = f"step_{idx+1}"
                lines.append(f'    {sid}["{step}"]')
                created_nodes.add(sid)

    if isinstance(edges, list) and edges:
        for edge in edges:
            if isinstance(edge, dict):
                src = sanitize_id(str(edge.get("from", "")))
                dst = sanitize_id(str(edge.get("to", "")))
                lbl = str(edge.get("label", ""))
                if src and dst:
                    if lbl:
                        lines.append(f'    {src} -->|"{lbl}"| {dst}')
                    else:
                        lines.append(f'    {src} --> {dst}')
    elif spec.interactions:
        for item in spec.interactions:
            if isinstance(item, (list, tuple)) and len(item) >= 3:
                src = sanitize_id(str(item[0]))
                dst = sanitize_id(str(item[1]))
                lbl = str(item[2])
                if lbl:
                    lines.append(f'    {src} -->|"{lbl}"| {dst}')
                else:
                    lines.append(f'    {src} --> {dst}')
    elif spec.steps and len(spec.steps) > 1:
        for i in range(len(spec.steps) - 1):
            lines.append(f'    step_{i+1} --> step_{i+2}')

    return "\n".join(lines)
