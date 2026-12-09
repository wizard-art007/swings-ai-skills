"""Stage token budget estimation and guard utilities."""

from typing import Any, Dict, List, Optional
from vendor.juliusbrussee_caveman.llm_token_budget_estimator import estimate_tokens


def _extract_token_count(res: Any) -> int:
    """Safely extract token count integer from estimate_tokens response."""
    if isinstance(res, (int, float)):
        return int(res)
    if isinstance(res, dict):
        for key in ("total_tokens", "tokens", "token_count", "prompt_tokens", "estimated_tokens"):
            if key in res and isinstance(res[key], (int, float)):
                return int(res[key])
    return 0


def _estimate_stage_tokens(prompt_or_msgs: Any, model: str) -> int:
    """Estimate token count for a stage's prompt or messages."""
    # If already a list of messages
    if isinstance(prompt_or_msgs, list):
        try:
            tokens = _extract_token_count(estimate_tokens(prompt_or_msgs, model=model))
            if tokens > 0:
                return tokens
        except Exception:
            pass

    # If it's a string prompt
    if isinstance(prompt_or_msgs, str):
        # First try wrapping in chat messages structure
        try:
            msgs = [{"role": "user", "content": prompt_or_msgs}]
            tokens = _extract_token_count(estimate_tokens(msgs, model=model))
            if tokens > 0:
                return tokens
        except Exception:
            pass

        # Try passing raw string
        try:
            tokens = _extract_token_count(estimate_tokens(prompt_or_msgs, model=model))
            if tokens > 0:
                return tokens
        except Exception:
            pass

    # Defensive fallback heuristic: ~4 chars per token
    if isinstance(prompt_or_msgs, str):
        text = prompt_or_msgs
    elif isinstance(prompt_or_msgs, list):
        text = " ".join(
            m.get("content", "") if isinstance(m, dict) else str(m)
            for m in prompt_or_msgs
        )
    else:
        text = str(prompt_or_msgs or "")

    return max(1, len(text.strip().split())) if text.strip() else 0


def estimate_stage_budget(
    stages: Optional[List[Dict[str, Any]]],
    max_budget: int = 4096,
    model: str = "gpt-4",
) -> Dict[str, Any]:
    """Calculate per-stage prompt token usage and verify workflow budget constraints.

    Args:
        stages: List of stage specifications containing stage name and prompt/messages.
        max_budget: Upper limit for total workflow tokens.
        model: Target LLM model for token estimation.

    Returns:
        Dict containing stage_tokens mapping, total_tokens, max_budget, and within_budget flag.
    """
    stage_tokens: Dict[str, int] = {}

    if stages:
        for idx, stage in enumerate(stages):
            if not isinstance(stage, dict):
                continue

            stage_name = str(stage.get("stage") or f"stage_{idx + 1}")

            if "messages" in stage and stage["messages"] is not None:
                content = stage["messages"]
            elif "prompt" in stage and stage["prompt"] is not None:
                content = stage["prompt"]
            elif "content" in stage and stage["content"] is not None:
                content = stage["content"]
            else:
                content = ""

            tokens = _estimate_stage_tokens(content, model=model)
            stage_tokens[stage_name] = stage_tokens.get(stage_name, 0) + tokens

    total_tokens = sum(stage_tokens.values())
    within_budget = total_tokens <= max_budget

    return {
        "stage_tokens": stage_tokens,
        "total_tokens": total_tokens,
        "max_budget": max_budget,
        "within_budget": within_budget,
        "model": model,
    }
