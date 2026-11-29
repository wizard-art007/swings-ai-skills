from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace
from vendor.juliusbrussee_caveman.llm_token_budget_estimator import estimate_tokens


def analyze_trace(messages, model="gpt-4"):
    """
    Parse execution messages, summarize agent steps, and estimate LLM token counts.

    :param messages: List of message dictionaries or execution steps.
    :param model: LLM model identifier string.
    :return: Dict containing 'step_count', 'token_estimate', and 'summary'.
    """
    if not messages:
        try:
            summary = summarize_trace([])
        except Exception:
            summary = ""
        return {
            "step_count": 0,
            "token_estimate": 0,
            "summary": summary if summary is not None else ""
        }

    step_count = len(messages)
    token_est = estimate_tokens(messages, model=model)

    try:
        summary = summarize_trace(messages)
    except Exception:
        summary = "\n".join(
            f"{m.get('role', 'agent')}: {m.get('content', str(m))}"
            if isinstance(m, dict) else str(m)
            for m in messages
        )

    return {
        "step_count": step_count,
        "token_estimate": token_est,
        "summary": summary
    }
