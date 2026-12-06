"""Flaky Test Pattern Detector module."""


def _normalize_status(status):
    """Normalize test outcome status strings."""
    if status is None:
        return "unknown"
    s = str(status).lower().strip()
    if s in ("passed", "pass", "success", "ok", "true", "p"):
        return "passed"
    if s in ("failed", "fail", "failure", "error", "false", "f"):
        return "failed"
    return s


def detect_flaky_patterns(history):
    """
    Analyze test run history to identify flaky test patterns.

    Args:
        history (list of dict): List of test execution entries.

    Returns:
        dict: Mapping of test names to flaky pattern detection results.
    """
    if not history:
        return {}

    tests = {}
    for entry in history:
        if not isinstance(entry, dict):
            continue
        test_name = (
            entry.get("test_name")
            or entry.get("test_id")
            or entry.get("name")
            or entry.get("id")
        )
        if not test_name:
            continue

        if test_name not in tests:
            tests[test_name] = []
        tests[test_name].append(entry)

    results = {}
    for test_name, entries in tests.items():
        by_run = {}
        total_passed = 0
        total_failed = 0

        for entry in entries:
            raw_status = (
                entry.get("status")
                or entry.get("outcome")
                or entry.get("result")
            )
            status = _normalize_status(raw_status)
            run_id = (
                entry.get("run_id")
                or entry.get("commit_id")
                or entry.get("build_id")
                or "default_run"
            )
            attempt = entry.get("attempt", 1)
            try:
                attempt = int(attempt)
            except (ValueError, TypeError):
                attempt = 1

            if status == "passed":
                total_passed += 1
            elif status == "failed":
                total_failed += 1

            if run_id not in by_run:
                by_run[run_id] = []
            by_run[run_id].append({"status": status, "attempt": attempt, "raw": entry})

        is_retry_passed = False
        is_intermittent = False

        # Check for retry passed within any run
        for run_id, run_entries in by_run.items():
            failed_attempts = [e["attempt"] for e in run_entries if e["status"] == "failed"]
            passed_attempts = [e["attempt"] for e in run_entries if e["status"] == "passed"]

            if failed_attempts and passed_attempts:
                if max(passed_attempts) > min(failed_attempts) or len(run_entries) > 1:
                    is_retry_passed = True
                    break

        # Check across runs if not retry passed
        if not is_retry_passed and len(by_run) > 1:
            run_outcomes = set()
            for run_id, run_entries in by_run.items():
                attempts_sorted = sorted(run_entries, key=lambda x: x["attempt"])
                run_outcomes.add(attempts_sorted[0]["status"])

            if "passed" in run_outcomes and "failed" in run_outcomes:
                is_intermittent = True

        if is_retry_passed:
            is_flaky = True
            pattern = "retry_passed"
        elif is_intermittent:
            is_flaky = True
            pattern = "intermittent"
        else:
            is_flaky = False
            pattern = "stable"

        results[test_name] = {
            "test_name": test_name,
            "is_flaky": is_flaky,
            "pattern": pattern,
            "total_runs": len(by_run),
            "passed_attempts": total_passed,
            "failed_attempts": total_failed,
            "total_attempts": len(entries),
        }

    return results
