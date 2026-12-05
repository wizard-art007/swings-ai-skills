"""Agent execution history memory compression module."""

from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace
from vendor.juliusbrussee_caveman.llm_token_budget_estimator import estimate_tokens


def _extract_int_token(res) -> int | None:
    """Extract integer token count from various vendor response formats."""
    if isinstance(res, (int, float)):
        return int(res)
    elif isinstance(res, dict):
        for key in ("total_tokens", "tokens", "token_count", "count"):
            if key in res and isinstance(res[key], (int, float)):
                return int(res[key])
    return None


def _estimate_text_tokens(text: str, model: str = "gpt-4") -> int:
    """Estimate token count using vendor tool with defensive fallbacks."""
    if not text:
        return 0

    messages = [{"role": "user", "content": text}]
    try:
        res = estimate_tokens(messages, model=model)
        val = _extract_int_token(res)
        if val is not None and val >= 0:
            return val
    except Exception:
        pass

    try:
        res = estimate_tokens(text, model=model)
        val = _extract_int_token(res)
        if val is not None and val >= 0:
            return val
    except Exception:
        pass

    return max(1, len(text) // 4)


def compress_agent_history(history, model: str = "gpt-4") -> dict:
    """Compress agent execution history traces into concise prompt context.

    Args:
        history: List of trace steps or history strings/dict objects.
        model: Target LLM model name for token estimation.

    Returns:
        Dict containing summary, original_tokens, compressed_tokens, and model.
    """
    if history is None:
        return {
            "summary": "",
            "original_tokens": 0,
            "compressed_tokens": 0,
            "model": model,
        }

    if isinstance(history, (str, dict)):
        history_list = [history]
    elif isinstance(history, list):
        history_list = history
    elif hasattr(history, "__iter__"):
        history_list = list(history)
    else:
        history_list = [history]

    if not history_list:
        return {
            "summary": "",
            "original_tokens": 0,
            "compressed_tokens": 0,
            "model": model,
        }

    formatted_steps = []
    for step in history_list:
        if isinstance(step, str):
            formatted_steps.append(step)
        elif isinstance(step, dict):
            step_str = (
                step.get("action")
                or step.get("step")
                or step.get("content")
                or str(step)
            )
            formatted_steps.append(step_str)
        else:
            formatted_steps.append(str(step))

    original_text = "\n".join(formatted_steps)
    original_tokens = _estimate_text_tokens(original_text, model=model)

    summary_text = ""
    try:
        raw_summary = summarize_trace(formatted_steps)
        if isinstance(raw_summary, str):
            summary_text = raw_summary
        elif isinstance(raw_summary, dict):
            summary_text = (
                raw_summary.get("summary")
                or raw_summary.get("text")
                or raw_summary.get("result")
                or str(raw_summary)
            )
        else:
            summary_text = str(raw_summary) if raw_summary is not None else ""
    except Exception:
        summary_text = " | ".join(formatted_steps)

    if not summary_text:
        summary_text = original_text

    compressed_tokens = _estimate_text_tokens(summary_text, model=model)

    if compressed_tokens > original_tokens:
        summary_text = original_text
        compressed_tokens = original_tokens

    return {
        "summary": summary_text,
        "original_tokens": original_tokens,
        "compressed_tokens": compressed_tokens,
        "model": model,
    }
