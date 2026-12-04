"""Task Prompt Routing module.

Routes complex natural language task prompts to specific agent personas
using keyword routing rules, leveraging the vendor skill tool.
"""

from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt


def route_task(prompt: str) -> dict:
    """Route a task prompt to an appropriate agent persona.

    Args:
        prompt: The natural language task prompt to route.

    Returns:
        A dictionary containing at least an 'agent' key with the routed
        agent persona name.
    """
    if not prompt or not isinstance(prompt, str):
        return {"agent": "default_agent", "reason": "empty or invalid prompt"}

    try:
        result = route_prompt(prompt)
    except Exception:
        return {"agent": "default_agent", "reason": "routing error"}

    if isinstance(result, dict):
        agent = result.get("agent", "")
        if not agent:
            agent = "default_agent"
        return {"agent": agent, "reason": result.get("reason", "keyword match")}

    if isinstance(result, str):
        return {"agent": result if result else "default_agent", "reason": "keyword match"}

    return {"agent": "default_agent", "reason": "unexpected result type"}
