"""Prompt router module for routing prompts to agents and calculating token budgets."""

from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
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


def _estimate_prompt_tokens(text: str, model: str) -> int:
    """Estimate token count using vendor tool with defensive fallbacks."""
    if not text:
        return 0

    # Attempt 1: Standard LLM messages payload
    messages = [{"role": "user", "content": text}]
    try:
        res = estimate_tokens(messages, model=model)
        val = _extract_int_token(res)
        if val is not None and val > 0:
            return val
    except Exception:
        pass

    # Attempt 2: Direct text input
    try:
        res = estimate_tokens(text, model=model)
        val = _extract_int_token(res)
        if val is not None and val > 0:
            return val
    except Exception:
        pass

    # Fallback heuristic: approx 4 chars per token, at least 1 token for non-empty text
    return max(1, len(text) // 4)


def _route_prompt_safe(prompt_item):
    """Safely invoke route_prompt tool handling various prompt types."""
    text = ""
    if isinstance(prompt_item, dict):
        text = prompt_item.get("text") or prompt_item.get("content") or ""
        if not text:
            text = str(prompt_item)
    elif isinstance(prompt_item, str):
        text = prompt_item
    else:
        text = str(prompt_item) if prompt_item is not None else ""

    target_agent = "general"
    try:
        target_agent = route_prompt(text)
    except Exception:
        try:
            target_agent = route_prompt(prompt_item)
        except Exception:
            target_agent = "general"

    return text, target_agent


def dispatch_and_budget(prompts, model: str = "gpt-4") -> dict:
    """Dispatch user prompts to agent roles and estimate token budget requirements.

    Args:
        prompts: List of prompt dicts or prompt strings.
        model: Target LLM model name.

    Returns:
        Dict containing routed prompts, individual token estimates, and total_tokens.
    """
    if prompts is None:
        return {"routes": [], "total_tokens": 0, "model": model}

    if not isinstance(prompts, list):
        prompts = [prompts]

    routes = []
    total_tokens = 0

    for item in prompts:
        if isinstance(item, dict):
            prompt_id = item.get("id")
            text, raw_agent = _route_prompt_safe(item)
        else:
            prompt_id = None
            text, raw_agent = _route_prompt_safe(item)

        tokens = _estimate_prompt_tokens(text, model)

        agent_name = raw_agent
        if isinstance(raw_agent, dict):
            agent_name = (
                raw_agent.get("agent")
                or raw_agent.get("agent_type")
                or raw_agent.get("target")
                or "general"
            )

        route_entry = {
            "id": prompt_id,
            "text": text,
            "agent": agent_name,
            "tokens": tokens,
        }

        routes.append(route_entry)
        total_tokens += tokens

    return {
        "routes": routes,
        "total_tokens": total_tokens,
        "model": model,
    }
