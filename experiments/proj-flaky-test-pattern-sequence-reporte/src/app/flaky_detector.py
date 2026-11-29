"""Flaky test pattern detector module."""

def detect_flaky_patterns(history):
    """
    Analyze test run histories to identify flaky test patterns.

    Args:
        history (list of dict): List of test run dictionaries containing:
            - test_id (str): Unique test identifier
            - outcome (str): 'pass', 'passed', 'fail', or 'failed'
            - attempt (int): Attempt number (1-based)
            - commit_id (str): Associated commit ID

    Returns:
        dict: Report containing:
            - flaky_tests (dict): Mapping test_id to flaky pattern details
            - total_flaky (int): Count of flaky tests
            - total_tests (int): Total unique tests evaluated
            - flaky_rate (float): Ratio of flaky tests to total tests
    """
    if not history:
        return {
            "flaky_tests": {},
            "total_flaky": 0,
            "total_tests": 0,
            "flaky_rate": 0.0
        }

    tests_history = {}
    for entry in history:
        tid = entry.get("test_id")
        if not tid:
            continue
        if tid not in tests_history:
            tests_history[tid] = []
        tests_history[tid].append(entry)

    flaky_tests = {}

    for tid, runs in tests_history.items():
        commits = {}
        for r in runs:
            outcome = str(r.get("outcome", "")).lower()
            if outcome in ("pass", "passed"):
                norm_outcome = "pass"
            elif outcome in ("fail", "failed"):
                norm_outcome = "fail"
            else:
                norm_outcome = outcome

            cid = r.get("commit_id", "default")
            if cid not in commits:
                commits[cid] = []
            commits[cid].append({**r, "norm_outcome": norm_outcome})

        is_retry_pass = False
        is_inconsistent_commit = False

        # Check commit-level retry patterns
        for cid, commit_runs in commits.items():
            commit_outcomes = {r["norm_outcome"] for r in commit_runs}
            if ("fail" in commit_outcomes and "pass" in commit_outcomes) or any(
                r.get("attempt", 1) > 1 and r["norm_outcome"] == "pass" for r in commit_runs
            ):
                is_retry_pass = True
                break

        if not is_retry_pass:
            # Check for inconsistent outcomes across commits
            commit_summary = set()
            for cid, commit_runs in commits.items():
                outcomes = {r["norm_outcome"] for r in commit_runs if r["norm_outcome"] in ("pass", "fail")}
                if len(outcomes) == 1:
                    commit_summary.add(next(iter(outcomes)))
            if "pass" in commit_summary and "fail" in commit_summary:
                is_inconsistent_commit = True

        pattern = None
        if is_retry_pass:
            pattern = "retry_pass"
        elif is_inconsistent_commit:
            pattern = "inconsistent_commit"

        if pattern:
            fails_count = sum(1 for r in runs if str(r.get("outcome", "")).lower() in ("fail", "failed"))
            passes_count = sum(1 for r in runs if str(r.get("outcome", "")).lower() in ("pass", "passed"))
            flaky_tests[tid] = {
                "test_id": tid,
                "pattern": pattern,
                "history": runs,
                "total_attempts": len(runs),
                "fails": fails_count,
                "passes": passes_count
            }

    total_tests = len(tests_history)
    total_flaky = len(flaky_tests)
    flaky_rate = (total_flaky / total_tests) if total_tests > 0 else 0.0

    return {
        "flaky_tests": flaky_tests,
        "total_flaky": total_flaky,
        "total_tests": total_tests,
        "flaky_rate": flaky_rate
    }
