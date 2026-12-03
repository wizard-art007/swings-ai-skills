from vendor.the_pr_agent_pr_agent.pr_agent_sim import parse_git_diff
from vendor.karatelabs_karate.karate_sim import parse_karate_feature, match_pattern


def parse_release_diff(diff_text: str):
    """
    Parse release diffs using parse_git_diff and return structural changes.
    Validates object attributes and data types carefully against expected interfaces.
    """
    if not isinstance(diff_text, str):
        return []
    
    try:
        file_diffs = parse_git_diff(diff_text)
    except Exception:
        return []

    results = []
    if not file_diffs:
        return results

    for fd in file_diffs:
        # Validate fd attributes per FileDiff interface expectations
        filename = getattr(fd, "file_path", None) or getattr(fd, "filename", None) or "unknown"
        additions = getattr(fd, "additions", [])
        deletions = getattr(fd, "deletions", [])
        
        results.append({
            "file": filename,
            "additions": list(additions) if isinstance(additions, (list, tuple)) else [],
            "deletions": list(deletions) if isinstance(deletions, (list, tuple)) else []
        })

    return results


def parse_release_contract(feature_text: str):
    """
    Parse Karate feature specifications using parse_karate_feature.
    """
    if not isinstance(feature_text, str):
        return []
    try:
        return parse_karate_feature(feature_text)
    except Exception:
        return []
