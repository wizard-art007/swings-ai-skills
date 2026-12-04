"""Agent Execution Contract Evaluator module.

Evaluates full agent task workflows by routing prompts, deriving relational
schemas, and verifying output JSON payloads against Karate contract patterns.
"""

from typing import Any, Dict, List
from vendor.karatelabs_karate.karate_sim import match_pattern
from app.router import route_task
from app.schema import build_schema_for_task


def _is_passed(match_result: Any) -> bool:
    """Safely convert various match_pattern return types to a boolean."""
    if isinstance(match_result, bool):
        return match_result
    if isinstance(match_result, dict):
        for key in ("passed", "matched", "pass", "success", "result", "valid"):
            if key in match_result:
                return bool(match_result[key])
        if "errors" in match_result:
            return len(match_result["errors"]) == 0
        return True
    if isinstance(match_result, (list, tuple)):
        return bool(match_result[0]) if len(match_result) > 0 else False
    return bool(match_result)


def evaluate_agent_workflow(
    prompt: str,
    sample_output: Any,
    pattern: Any
) -> Dict[str, Any]:
    """Evaluate a full agent task workflow.

    Routes prompt to an agent persona, derives relational schema for the task,
    and evaluates sample output JSON payload against Karate contract pattern.

    Args:
        prompt: Natural language description of domain requirements/task.
        sample_output: Actual JSON payload or dict produced by agent execution.
        pattern: Expected Karate contract pattern (dict or schema).

    Returns:
        Dict containing at least 'passed', 'routed_agent', and 'erd_schema'.
    """
    routed_agent = "default_agent"
    if prompt and isinstance(prompt, str):
        try:
            route_info = route_task(prompt)
            if isinstance(route_info, dict):
                routed_agent = route_info.get("agent", "default_agent")
            elif isinstance(route_info, str) and route_info:
                routed_agent = route_info
        except Exception:
            routed_agent = "default_agent"

    erd_schema: Any = ""
    tables: List[Any] = []
    if prompt and isinstance(prompt, str):
        try:
            schema_info = build_schema_for_task(prompt)
            if isinstance(schema_info, dict):
                erd_schema = schema_info.get("erd")
                if erd_schema is None:
                    erd_schema = schema_info
                tables = schema_info.get("tables", [])
            else:
                erd_schema = schema_info
        except Exception:
            erd_schema = ""

    passed = False
    reason = ""
    if sample_output is not None and pattern is not None:
        try:
            match_res = match_pattern(sample_output, pattern)
            passed = _is_passed(match_res)
        except Exception as err:
            passed = False
            reason = str(err)
    else:
        reason = "sample_output or pattern is None"

    return {
        "passed": passed,
        "routed_agent": routed_agent,
        "erd_schema": erd_schema,
        "tables": tables,
        "reason": reason
    }
