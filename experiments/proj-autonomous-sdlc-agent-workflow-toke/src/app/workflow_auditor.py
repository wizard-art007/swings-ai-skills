"""Workflow Trace Summarizer and Auditor.

Generates an audit report of workflow progress and memory traces using ECC trace
summarization and Mermaid diagram rendering.
"""

from datetime import datetime, timezone
from typing import Any, Dict, Optional

from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace
from vendor.affaan_m_ecc.ecc_diagram import render_diagram_kroki, text_to_mermaid


def generate_workflow_diagram(
    workflow_result: Optional[Dict[str, Any]] = None,
    diagram_type: str = "sequence",
) -> str:
    """Generate a Mermaid diagram source representing workflow steps or stages.

    Args:
        workflow_result: Workflow outcome dictionary.
        diagram_type: Type of diagram to generate ("sequence" or "flowchart").

    Returns:
        Mermaid diagram specification string.
    """
    if not isinstance(workflow_result, dict):
        workflow_result = {}

    title = (
        workflow_result.get("workflow_title")
        or workflow_result.get("title")
        or "SDLC Workflow"
    )
    steps = (
        workflow_result.get("steps_trace")
        or workflow_result.get("trace")
        or workflow_result.get("memory_trace")
        or []
    )

    if diagram_type == "sequence":
        lines = ["sequenceDiagram", "    autonumber", f"    %% {title}"]
        if isinstance(steps, list) and steps:
            for item in steps:
                if isinstance(item, dict):
                    step_name = str(item.get("step") or item.get("name") or "Agent")
                    action = str(
                        item.get("action") or item.get("details") or "executed"
                    )
                    status = str(item.get("status") or "ok")
                    label = f"{action} ({status})"
                    lines.append(f"    Orchestrator->>{step_name}: {label}")
                else:
                    lines.append(f"    Orchestrator->>Agent: {str(item)}")
        else:
            lines.append("    Orchestrator->>Agent: start workflow")
        return "\n".join(lines)

    desc = f"SDLC Workflow: {title}. Status: {workflow_result.get('status', 'unknown')}"
    try:
        return text_to_mermaid(desc)
    except Exception:
        return f"graph TD\n    A[{title}] --> B[{workflow_result.get('status', 'unknown')}]"


def render_workflow_diagram(
    diagram_source: str,
    diagram_type: str = "mermaid",
    format_type: str = "svg",
) -> Any:
    """Render a diagram source using the Kroki API skill tool.

    Args:
        diagram_source: Raw diagram text (e.g., Mermaid source).
        diagram_type: Type of diagram supported by Kroki.
        format_type: Output format (svg, png, etc.).

    Returns:
        Rendered output or response payload.
    """
    try:
        return render_diagram_kroki(diagram_source, diagram_type, format_type)
    except Exception as exc:
        return {"error": str(exc)}


def generate_sdlc_audit_report(
    workflow_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Generate an audit report of workflow progress and memory traces.

    Args:
        workflow_result: Result dictionary output from an SDLC workflow run.

    Returns:
        Dict containing workflow_title, status, stages, trace_summary,
        token_usage, audit_timestamp, and diagram source.
    """
    if not isinstance(workflow_result, dict):
        workflow_result = {}

    title = (
        workflow_result.get("workflow_title")
        or workflow_result.get("title")
        or "Untitled Workflow"
    )
    status = str(workflow_result.get("status", "unknown"))
    stages = workflow_result.get("stages", {})
    if not isinstance(stages, (dict, list)):
        stages = {}

    token_usage = workflow_result.get("token_usage", {})
    if not isinstance(token_usage, dict):
        token_usage = {"total_tokens": 0, "max_tokens": 0}

    steps_trace = (
        workflow_result.get("steps_trace")
        or workflow_result.get("trace")
        or workflow_result.get("memory_trace")
        or []
    )

    trace_summary = None
    if steps_trace:
        try:
            trace_summary = summarize_trace(steps_trace)
        except Exception:
            pass

    if not trace_summary:
        if isinstance(steps_trace, list):
            summary_parts = []
            for idx, step in enumerate(steps_trace):
                if isinstance(step, dict):
                    s_name = (
                        step.get("step") or step.get("name") or f"step_{idx + 1}"
                    )
                    s_action = step.get("action") or step.get("details") or ""
                    s_status = step.get("status") or "ok"
                    summary_parts.append(
                        f"{s_name}: {s_action} [{s_status}]".strip()
                    )
                else:
                    summary_parts.append(str(step))
            trace_summary = (
                "; ".join(summary_parts) if summary_parts else "No trace recorded."
            )
        else:
            trace_summary = str(steps_trace)

    diagram_source = generate_workflow_diagram(workflow_result)

    return {
        "workflow_title": title,
        "status": status,
        "stages": stages,
        "trace_summary": trace_summary,
        "token_usage": token_usage,
        "audit_timestamp": datetime.now(timezone.utc).isoformat(),
        "diagram": diagram_source,
    }
