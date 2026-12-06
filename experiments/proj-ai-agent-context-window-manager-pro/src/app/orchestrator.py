"""AI Agent Context Window Manager Orchestrator module.

Integrates prompt routing, trace memory compression, and context budget validation
into an execution plan.
"""

from app.memory import compress_agent_history
from vendor.affaan_m_ecc.ecc_diagram import render_diagram_kroki, text_to_mermaid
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


def _estimate_tokens_safe(text: str, model: str = "gpt-4") -> int:
    """Estimate token count for text safely with vendor tools and fallbacks."""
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


def _route_user_request(user_request: str) -> str:
    """Route user request to assigned agent using vendor tool with fallback heuristics."""
    if not user_request:
        return "general_agent"

    req_str = str(user_request).strip()
    try:
        res = route_prompt(req_str)
        if isinstance(res, str) and res.strip():
            return res.strip()
        elif isinstance(res, dict):
            agent = (
                res.get("assigned_agent")
                or res.get("agent")
                or res.get("target_agent")
                or res.get("role")
                or res.get("type")
            )
            if agent and isinstance(agent, str):
                return agent.strip()
    except Exception:
        pass

    lower_req = req_str.lower()
    if any(k in lower_req for k in ["audit", "test", "qa", "verify", "check"]):
        return "qa_agent"
    elif any(k in lower_req for k in ["fix", "code", "refactor", "build", "develop"]):
        return "developer_agent"
    elif any(k in lower_req for k in ["doc", "diagram", "summary", "explain"]):
        return "documentation_agent"

    return "general_agent"


def generate_execution_diagram(description: str, diagram_type: str = "sequenceDiagram") -> str:
    """Generate Mermaid diagram source for execution plan or description."""
    if not isinstance(description, str):
        description = str(description) if description is not None else ""

    if not description.strip():
        description = "Execution Plan Overview"

    try:
        mermaid_code = text_to_mermaid(description)
        if isinstance(mermaid_code, str) and mermaid_code.strip():
            return mermaid_code
    except Exception:
        pass

    clean_desc = description.replace('"', "'")
    return (
        f"sequenceDiagram\n"
        f"    User->>Agent: {clean_desc}\n"
        f"    Agent->>User: Plan Executed"
    )


def render_execution_diagram(diagram_source: str, diagram_type: str = "mermaid", format_type: str = "png"):
    """Render a diagram source using Kroki service integration tool."""
    try:
        return render_diagram_kroki(diagram_source, diagram_type, format_type)
    except Exception:
        return None


def plan_agent_execution(
    user_request,
    history=None,
    max_tokens: int = 1000,
    model: str = "gpt-4",
) -> dict:
    """Integrate prompt routing, trace memory compression, and context budget validation into an execution plan.

    Args:
        user_request: User prompt string or dictionary input.
        history: Agent execution history trace (list or text).
        max_tokens: Maximum token budget constraint.
        model: LLM model name.

    Returns:
        Dict containing assigned_agent, context_summary, within_budget, budget_remaining, etc.
    """
    if isinstance(user_request, dict):
        req_text = (
            user_request.get("request")
            or user_request.get("prompt")
            or user_request.get("text")
            or user_request.get("user_request")
            or str(user_request)
        )
    elif user_request is None:
        req_text = ""
    else:
        req_text = str(user_request)

    try:
        max_tokens_val = int(max_tokens)
    except (ValueError, TypeError):
        max_tokens_val = 1000

    assigned_agent = _route_user_request(req_text)

    mem_result = compress_agent_history(history, model=model)
    context_summary = mem_result.get("summary", "") if isinstance(mem_result, dict) else ""

    request_tokens = _estimate_tokens_safe(req_text, model=model)
    compressed_history_tokens = (
        mem_result.get("compressed_tokens", 0)
        if isinstance(mem_result, dict)
        else _estimate_tokens_safe(context_summary, model=model)
    )

    total_tokens = request_tokens + compressed_history_tokens
    within_budget = total_tokens <= max_tokens_val
    budget_remaining = max_tokens_val - total_tokens

    diagram_desc = f"Route '{req_text[:50]}' to {assigned_agent} with context summary"
    diagram_str = generate_execution_diagram(diagram_desc)

    return {
        "assigned_agent": assigned_agent,
        "context_summary": context_summary,
        "within_budget": within_budget,
        "budget_remaining": budget_remaining,
        "total_tokens": total_tokens,
        "prompt_tokens": request_tokens,
        "history_tokens": compressed_history_tokens,
        "user_request": req_text,
        "model": model,
        "max_tokens": max_tokens_val,
        "diagram": diagram_str,
    }
