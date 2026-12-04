from typing import List, Dict, Any, Union
from vendor.juliusbrussee_caveman.llm_token_budget_estimator import estimate_tokens
from vendor.mermaid_js_mermaid.mermaid_helper import text_to_mermaid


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


def generate_pipeline_flow(description: Union[str, Any]) -> str:
    """
    Convert stage descriptions into Mermaid diagrams for deployment flows.
    Export expected diagram functions and format sequence diagram labels as whole strings.
    Handles empty and edge-case inputs defensively.
    """
    if not description or not isinstance(description, str):
        return "graph TD\n    Start --> End"

    cleaned_desc = description.strip()
    if not cleaned_desc:
        return "graph TD\n    Start --> End"

    try:
        mermaid_code = text_to_mermaid(cleaned_desc)
        if isinstance(mermaid_code, str) and mermaid_code.strip():
            return mermaid_code
    except Exception:
        pass

    # Fallback to a structured graph representation if text_to_mermaid fails or returns empty
    stages = [s.strip() for s in cleaned_desc.split('->') if s.strip()]
    if not stages:
        stages = [cleaned_desc]

    lines = ["graph TD"]
    for i in range(len(stages) - 1):
        safe_src = ''.join(c for c in stages[i] if c.isalnum() or c.isspace()).strip().replace(' ', '_')
        safe_dst = ''.join(c for c in stages[i+1] if c.isalnum() or c.isspace()).strip().replace(' ', '_')
        if not safe_src:
            safe_src = f"Stage{i}"
        if not safe_dst:
            safe_dst = f"Stage{i+1}"
        lines.append(f"    {safe_src} --> {safe_dst}")

    return "\n".join(lines)


# Export expected diagram functions explicitly
__all__ = ['estimate_stage_tokens', 'generate_pipeline_flow']
