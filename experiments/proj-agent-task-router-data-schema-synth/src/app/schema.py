"""Agent Schema Generation module.

Synthesizes ERD database structures based on domain requirements extracted
during agent routing using vendor skill tools.
"""

from typing import Any, Dict
from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
from vendor.drawdb_io_drawdb.erd_generator import generate_erd


def build_schema_for_task(prompt: str) -> Dict[str, Any]:
    """Build an ERD schema and table definitions for a given task prompt.

    Args:
        prompt: Natural language description of domain requirements.

    Returns:
        A dictionary containing at least 'erd' and 'tables' keys.
    """
    if not prompt or not isinstance(prompt, str):
        return {
            "erd": "",
            "tables": [],
            "agent": "default_agent",
            "reason": "empty or invalid prompt"
        }

    routed_agent = "default_agent"
    try:
        route_res = route_prompt(prompt)
        if isinstance(route_res, dict):
            routed_agent = route_res.get("agent", "default_agent")
        elif isinstance(route_res, str) and route_res:
            routed_agent = route_res
    except Exception:
        pass

    try:
        raw_erd = generate_erd(prompt)
    except Exception:
        raw_erd = {}

    erd_val = ""
    tables_val = []

    if isinstance(raw_erd, dict):
        erd_val = raw_erd.get("erd")
        if erd_val is None:
            erd_val = raw_erd.get("diagram") or raw_erd.get("schema") or str(raw_erd)
        tables_val = raw_erd.get("tables")
        if tables_val is None:
            tables_val = []
    elif isinstance(raw_erd, str):
        erd_val = raw_erd
        tables_val = []
    elif raw_erd is not None:
        erd_val = str(raw_erd)
        tables_val = getattr(raw_erd, "tables", [])

    return {
        "erd": erd_val if erd_val is not None else "",
        "tables": tables_val if tables_val is not None else [],
        "agent": routed_agent
    }
