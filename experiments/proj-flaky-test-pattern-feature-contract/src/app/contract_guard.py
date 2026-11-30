"""Contract diff impact and assertion matching module."""

from vendor.the_pr_agent_pr_agent.pr_agent_sim import parse_git_diff
from vendor.karatelabs_karate.karate_sim import match_pattern


def evaluate_contract_drift(diff_text, expected_pattern, actual_payload):
    """Parse git diffs and evaluate expected JSON schema patterns against actual payloads.

    Args:
        diff_text (str): Unified git diff text.
        expected_pattern (dict): Expected JSON schema pattern (supports Karate markers like '#string').
        actual_payload (dict): Actual received payload.

    Returns:
        dict: Evaluation results containing 'has_diff', 'pattern_matched', and 'mismatches'.
    """
    file_diffs = parse_git_diff(diff_text)
    has_diff = len(file_diffs) > 0

    mismatches = []
    try:
        match_result = match_pattern(actual_payload, expected_pattern)
        pattern_matched = bool(match_result)
        if not pattern_matched:
            mismatches.append(f"Payload did not match expected pattern: {actual_payload} vs {expected_pattern}")
    except Exception as e:
        pattern_matched = False
        mismatches.append(str(e))

    return {
        "has_diff": has_diff,
        "pattern_matched": pattern_matched,
        "mismatches": mismatches,
    }
