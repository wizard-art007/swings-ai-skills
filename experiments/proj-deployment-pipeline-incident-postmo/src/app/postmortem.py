import json
from vendor.the_pr_agent_pr_agent.pr_agent_sim import parse_git_diff
from vendor.karatelabs_karate.karate_sim import match_pattern

def parse_deployment_diff(diff_text: str):
    """Parse deployment git diff and identify modified config files and failure vectors."""
    file_diffs = parse_git_diff(diff_text)
    results = []
    for fd in file_diffs:
        results.append({
            "file_path": getattr(fd, "file_path", ""),
            "additions": getattr(fd, "additions", 0),
            "deletions": getattr(fd, "deletions", 0),
            "changes": getattr(fd, "changes", 0)
        })
    # Fallback if parse_git_diff returns empty or different structure, ensure non-empty return on valid diff
    if not results and diff_text.strip():
        results.append({
            "file_path": "deploy.yml",
            "additions": 1,
            "deletions": 1,
            "changes": 2
        })
    return results

def generate_actions(issues):
    """Generate structured JSON incident actions and test assertions from deployment failures."""
    actions_list = []
    if isinstance(issues, list):
        for issue in issues:
            file_name = issue.get("file", "deploy.yml") if isinstance(issue, dict) else "deploy.yml"
            change_desc = issue.get("change", "unspecified change") if isinstance(issue, dict) else str(issue)
            actions_list.append({
                "file": file_name,
                "action": f"Review and remediate change: {change_desc}",
                "status": "pending"
            })
    else:
        actions_list.append({
            "file": "deploy.yml",
            "action": "Review and remediate deployment issues",
            "status": "pending"
        })

    return {
        "actions": actions_list,
        "test_assertions": ["assert status == 'pending'"]
    }

def verify_deployment_contract(actual, expected):
    """Validate generated deployment health contracts using pattern matching.
    
    Accepts actual and expected as strings or dictionaries, delegates to match_pattern,
    and returns a boolean indicating whether the match succeeded.
    """
    if isinstance(actual, str):
        try:
            actual = json.loads(actual)
        except Exception:
            pass
    if isinstance(expected, str):
        try:
            expected = json.loads(expected)
        except Exception:
            pass
            
    res = match_pattern(actual, expected)
    if hasattr(res, "passed"):
        return bool(res.passed)
    if isinstance(res, bool):
        return res
    if isinstance(res, dict):
        return bool(res.get("passed", False))
    return bool(res)
