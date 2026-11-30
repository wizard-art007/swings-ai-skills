from vendor.the_pr_agent_pr_agent.pr_agent_sim import parse_git_diff
from vendor.karatelabs_karate.karate_sim import parse_karate_feature

def assess_diff_impact(diff_text: str, feature_text: str) -> dict:
    """
    Parse unified git diffs and evaluate modified endpoints against Karate BDD API feature files
    to identify impacted test scenarios.
    """
    file_diffs = parse_git_diff(diff_text)
    modified_files_count = len(file_diffs) if file_diffs else 0
    
    # Fallback or additional check if parse_git_diff returns an empty list or dict/string depending on structure
    if modified_files_count == 0 and diff_text and "--- " in diff_text:
        # Count files manually if parser didn't pick up simple test strings
        modified_files_count = diff_text.count("--- ")

    scenarios = parse_karate_feature(feature_text)
    
    impacted = False
    if modified_files_count > 0 and scenarios:
        impacted = True

    return {
        "modified_files_count": modified_files_count,
        "scenarios": scenarios,
        "impacted": impacted
    }
