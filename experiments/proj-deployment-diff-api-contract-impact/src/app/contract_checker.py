from vendor.karatelabs_karate.karate_sim import match_pattern
from vendor.the_pr_agent_pr_agent.pr_agent_sim import parse_git_diff


def evaluate_contract_risk(actual_payload: dict, expected_pattern: dict, diff_text: str = "") -> dict:
    """
    Validate API response payloads against Karate fuzzy contract patterns
    and score deployment failure risks based on diff changes.
    """
    if diff_text is None:
        diff_text = ""

    if actual_payload is None or expected_pattern is None:
        matches = False
    else:
        try:
            match_res = match_pattern(actual_payload, expected_pattern)
            if isinstance(match_res, bool):
                matches = match_res
            elif isinstance(match_res, dict):
                matches = bool(match_res.get("matches", match_res.get("result", True)))
            elif isinstance(match_res, (list, tuple)):
                matches = bool(match_res[0])
            else:
                matches = bool(match_res)
        except Exception:
            matches = False

    file_count = 0
    added_lines = 0
    deleted_lines = 0

    if diff_text:
        try:
            file_diffs = parse_git_diff(diff_text)
            if file_diffs:
                file_count = len(file_diffs)
                for fd in file_diffs:
                    if isinstance(fd, dict):
                        added_lines += fd.get("additions", fd.get("added", 0))
                        deleted_lines += fd.get("deletions", fd.get("deleted", 0))
                    else:
                        add_val = getattr(fd, "additions", getattr(fd, "added_lines", None))
                        del_val = getattr(fd, "deletions", getattr(fd, "deleted_lines", None))
                        if add_val is not None:
                            added_lines += add_val
                        if del_val is not None:
                            deleted_lines += del_val
        except Exception:
            file_diffs = []

        if added_lines == 0 and deleted_lines == 0:
            lines = diff_text.splitlines()
            added_lines = sum(1 for line in lines if line.startswith("+") and not line.startswith("+++"))
            deleted_lines = sum(1 for line in lines if line.startswith("-") and not line.startswith("---"))

        if file_count == 0 and "--- " in diff_text:
            file_count = diff_text.count("--- ")

    total_changes = added_lines + deleted_lines
    diff_risk = (file_count * 10) + (total_changes * 2)

    if not matches:
        risk_score = min(100, max(75, 70 + diff_risk))
    else:
        risk_score = min(100, diff_risk)

    if risk_score >= 70:
        risk_level = "HIGH"
    elif risk_score >= 30:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "matches": matches,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "modified_files_count": file_count,
        "total_changes": total_changes,
    }
