from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace
from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
from app.flake_analyzer import analyze_flaky_agent_runs


def generate_diagnostic_report(trace, logs):
    """
    Synthesize execution trace summaries, flaky pattern detections,
    and diagnostic routing into a formatted report.

    Args:
        trace (list or str or None): Multi-step agent execution trace.
        logs (list or str or None): Execution or test result logs.

    Returns:
        dict: Diagnostic report dictionary containing at least:
            - summary (str): Summarized trace text.
            - markdown (str): Markdown formatted report with PlantUML diagram.
            - flaky_detected (bool): Flakiness detection status.
            - plantuml_sequence (str): Sequence diagram markup starting with @startuml.
    """
    # Defensive input handling for trace
    if trace is None:
        trace_list = []
    elif isinstance(trace, str):
        trace_list = [line.strip() for line in trace.splitlines() if line.strip()]
    elif isinstance(trace, (list, tuple, set)):
        trace_list = [str(item) for item in trace]
    else:
        trace_list = [str(trace)]

    # Defensive input handling for logs
    if logs is None:
        log_list = []
    elif isinstance(logs, str):
        log_list = [line.strip() for line in logs.splitlines() if line.strip()]
    elif isinstance(logs, (list, tuple, set)):
        log_list = [str(item) for item in logs]
    else:
        log_list = [str(logs)]

    # 1. Summarize Trace
    summary_text = ""
    try:
        from app.trace_router import process_agent_trace
        trace_result = process_agent_trace(trace_list)
        if isinstance(trace_result, dict):
            summary_text = str(
                trace_result.get("summary")
                or trace_result.get("trace_summary")
                or trace_result.get("result")
                or ""
            )
        elif isinstance(trace_result, str):
            summary_text = trace_result
    except Exception:
        summary_text = ""

    if not summary_text:
        try:
            summary_text = str(summarize_trace(trace_list))
        except Exception:
            summary_text = "\n".join(trace_list) if trace_list else "No execution trace provided."

    # 2. Route Diagnostic Prompt
    route_info = ""
    try:
        prompt_text = f"Diagnostic query: {summary_text}"
        route_info = str(route_prompt(prompt_text))
    except Exception:
        route_info = "general_diagnostic_agent"

    # 3. Analyze Flaky Failure Patterns & Obtain PlantUML Diagram
    try:
        flake_result = analyze_flaky_agent_runs(log_list)
    except Exception:
        flake_result = {}

    flaky_detected = bool(flake_result.get("flaky_detected", False))
    plantuml_sequence = flake_result.get("plantuml_sequence", "")

    # Fallback to ensure valid @startuml sequence markup
    if not isinstance(plantuml_sequence, str) or "@startuml" not in plantuml_sequence:
        lines = [
            "@startuml",
            "title Flaky Execution Sequence",
            "autonumber",
            "participant TestRunner",
            "participant AgentSystem",
        ]
        for line in log_list:
            clean_line = line.strip().replace('"', '\\"')
            if clean_line:
                lines.append(f'TestRunner -> AgentSystem : {clean_line}')
        lines.append("@enduml")
        plantuml_sequence = "\n".join(lines)

    # 4. Synthesize Markdown Report
    markdown_lines = [
        "# Agent Flaky Execution Diagnostic Report",
        "",
        "## Execution Trace Summary",
        summary_text,
        "",
        "## Diagnostic Routing",
        f"Routed Diagnostic Agent: {route_info}",
        "",
        "## Flaky Failure Analysis",
        f"Flakiness Detected: {flaky_detected}",
        "",
        "## Sequence Diagram",
        "```plantuml",
        plantuml_sequence,
        "```",
    ]
    markdown_report = "\n".join(markdown_lines)

    return {
        "summary": summary_text,
        "markdown": markdown_report,
        "flaky_detected": flaky_detected,
        "plantuml_sequence": plantuml_sequence,
        "route": route_info,
        "trace_summary": summary_text,
        "logs": log_list,
    }
