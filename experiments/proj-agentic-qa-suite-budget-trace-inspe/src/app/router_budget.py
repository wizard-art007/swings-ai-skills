"""Milestone 1: prompt router and token budget estimator.

Routes incoming prompts to targeted agent types and calculates token budgets
per prompt and the batch total, using the vendored skill tools.
"""

from typing import Any, Dict, List

from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
from vendor.juliusbrussee_caveman.llm_token_budget_estimator import estimate_tokens


def _estimate_prompt_tokens(prompt: str, model: str) -> int:
    """Estimate the token count for a single prompt using the skill tool.

    The vendored estimator expects a list of messages; we wrap the prompt in a
    single user message so the interface matches the tool contract.
    """
    messages = [{"role": "user", "content": prompt}]
    try:
        tokens = estimate_tokens(messages, model)
    except Exception:
        # Fallback to a simple heuristic if the estimator is unavailable.
        tokens = max(1, len(prompt) // 4)
    return int(tokens)


def analyze_prompts_and_budget(prompts: List[str], model: str = "gpt-4") -> Dict[str, Any]:
    """Route each prompt to an agent type and compute token budgets.

    Args:
        prompts: List of prompt strings to analyze.
        model: Model identifier used for token estimation.

    Returns:
        A dict with:
            - 'routes': list of per-prompt dicts with 'prompt', 'agent_type',
              and 'tokens'.
            - 'total_tokens': sum of tokens across all prompts.
            - 'model': the model identifier used.
    """
    routes: List[Dict[str, Any]] = []
    total_tokens = 0

    for prompt in prompts:
        agent_type = route_prompt(prompt)
        tokens = _estimate_prompt_tokens(prompt, model)
        total_tokens += tokens
        routes.append(
            {
                "prompt": prompt,
                "agent_type": agent_type,
                "tokens": tokens,
            }
        )

    return {
        "routes": routes,
        "total_tokens": total_tokens,
        "model": model,
    }
