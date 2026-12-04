from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace
from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt


def process_agent_trace(trace):
    """
    Summarize multi-step agent execution traces and determine diagnostic agent routing.

    Args:
        trace (list or str or None): Multi-step execution trace lines/logs.

    Returns:
        dict: Diagnostic routing result containing at least:
            - summary (str): Summarized trace text.
            - agent_type (str): The target diagnostic agent type.
    """
    if trace is None:
        trace_list = []
    elif isinstance(trace, str):
        trace_list = [trace]
    elif isinstance(trace, (list, tuple)):
        trace_list = [str(item) for item in trace]
    else:
        trace_list = [str(trace)]

    summary_text = ""
    if trace_list:
        try:
            raw_summary = summarize_trace(trace_list)
            if isinstance(raw_summary, dict):
                summary_text = (
                    raw_summary.get("summary")
                    or raw_summary.get("text")
                    or str(raw_summary)
                )
            elif isinstance(raw_summary, str):
                summary_text = raw_summary
            elif raw_summary is not None:
                summary_text = str(raw_summary)
        except Exception:
            summary_text = ""

    if not summary_text:
        if trace_list:
            summary_text = " ".join(trace_list)
        else:
            summary_text = "No execution trace steps provided."

    prompt_for_routing = f"{summary_text}\n" + "\n".join(trace_list) if trace_list else summary_text

    agent_type = "general_diagnostic"
    try:
        raw_route = route_prompt(prompt_for_routing)
        if isinstance(raw_route, dict):
            agent_type = (
                raw_route.get("agent_type")
                or raw_route.get("route")
                or raw_route.get("target_agent")
                or raw_route.get("agent")
                or "general_diagnostic"
            )
        elif isinstance(raw_route, str) and raw_route.strip():
            agent_type = raw_route.strip()
    except Exception:
        agent_type = "general_diagnostic"

    if not isinstance(agent_type, str) or not agent_type:
        agent_type = "general_diagnostic"

    return {
        "summary": summary_text,
        "agent_type": agent_type,
        "trace": trace_list,
    }
