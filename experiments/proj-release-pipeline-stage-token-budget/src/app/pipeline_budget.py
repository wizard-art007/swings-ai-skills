from typing import List, Dict, Any, Union
from vendor.juliusbrussee_caveman.llm_token_budget_estimator import estimate_tokens


def estimate_stage_tokens(messages: Union[List[Dict[str, Any]], Any], model: str = 'gpt-4') -> int:
    """
    Estimate token counts for release stage prompt messages using the vendor token estimator tool.
    Handles empty and edge-case inputs defensively.
    """
    if not messages or not isinstance(messages, (list, tuple)):
        return 0

    try:
        tokens = estimate_tokens(messages, model)
        if isinstance(tokens, int) and tokens >= 0:
            return tokens
    except Exception:
        pass

    # Fallback basic estimate if estimator fails or encounters edge cases
    total_chars = 0
    for msg in messages:
        if isinstance(msg, dict):
            content = msg.get('content', '')
            if isinstance(content, str):
                total_chars += len(content)
            role = msg.get('role', '')
            if isinstance(role, str):
                total_chars += len(role)
        elif isinstance(msg, str):
            total_chars += len(msg)

    return max(1, total_chars // 4) if total_chars > 0 else 0
