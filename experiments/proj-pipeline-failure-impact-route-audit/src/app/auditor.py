from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
from vendor.the_pr_agent_pr_agent.pr_agent_sim import parse_git_diff

def analyze_pipeline_failure(diff_text: str, error_log: str) -> dict:
    """
    Analyze deployment pipeline diffs and route failure prompts to remediation agents.
    Validates input attributes and data types carefully against expected interfaces.
    """
    if not isinstance(diff_text, str):
        diff_text = str(diff_text) if diff_text is not None else ""
    if not isinstance(error_log, str):
        error_log = str(error_log) if error_log is not None else ""

    # Parse git diff using the vendor skill tool
    diff_summary = parse_git_diff(diff_text)

    # Combine context for routing or route the error prompt directly
    routing_prompt = f"{error_log} | Changes: {diff_text}"
    agent_routing = route_prompt(routing_prompt)

    return {
        "diff_summary": diff_summary,
        "agent": agent_routing,
        "error_log": error_log
    }
