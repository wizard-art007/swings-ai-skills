from app.sequence_exporter import export_trace_sequence
from app.trace_auditor import analyze_trace


def build_audit_report(trace_payload):
    """
    Combine agent trace analysis, token metrics, and sequence diagram markup into a Markdown audit report.

    :param trace_payload: Dict containing 'title', 'model', 'messages', and 'interactions'.
    :return: Markdown report string.
    """
    if not isinstance(trace_payload, dict):
        trace_payload = {}

    title = trace_payload.get("title") or "Trace Audit"
    model = trace_payload.get("model") or "gpt-4"
    messages = trace_payload.get("messages") or []
    interactions = trace_payload.get("interactions") or []

    analysis = analyze_trace(messages, model=model)
    step_count = analysis.get("step_count", 0)
    token_estimate = analysis.get("token_estimate", 0)
    summary = analysis.get("summary", "")

    sequence_diagram = export_trace_sequence(interactions, title=title)

    lines = [
        f"# Agent Audit: {title}",
        "",
        "## Overview",
        f"- **Model**: {model}",
        f"- **Step Count**: {step_count}",
        f"- **Token Estimate**: {token_estimate}",
        "",
    ]

    if summary:
        lines.extend([
            "## Summary",
            str(summary),
            "",
        ])

    lines.extend([
        "## Sequence Diagram",
        "```plantuml",
        str(sequence_diagram),
        "```",
        "",
    ])

    return "\n".join(lines)
