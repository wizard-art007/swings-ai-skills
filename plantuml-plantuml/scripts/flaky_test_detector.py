"""Flaky Test Pattern Detector module.

Detects flaky test patterns from a list of test execution entries.

Only the Python standard library is used. No network, subprocess, or
file-deletion operations are performed.
"""


def _normalize_status(status):
    """Normalize test outcome status strings to a canonical form."""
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
        history (list of dict): List of test execution entries. Each entry
            should contain at least a test identifier (``test_name`` /
            ``test_id`` / ``name`` / ``id``), a status (``status`` /
            ``outcome`` / ``result``), and optionally ``run_id`` and
            ``attempt``.

    Returns:
        dict: Mapping of test names to flaky pattern detection results. Each
            value is a dict with keys ``test_name``, ``is_flaky``,
            ``pattern`` (one of ``retry_passed`` / ``intermittent`` /
            ``stable``), ``total_runs``, ``passed_attempts``,
            ``failed_attempts`` and ``total_attempts``.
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


def summarize(results):
    """
    Produce a compact summary of detection results.

    Args:
        results (dict): Output of :func:`detect_flaky_patterns`.

    Returns:
        dict: Summary with ``total_tests``, ``total_flaky``, ``flaky_rate``
            and a ``flaky_tests`` mapping of flaky test names to their
            detected pattern.
    """
    if not results:
        return {
            "total_tests": 0,
            "total_flaky": 0,
            "flaky_rate": 0.0,
            "flaky_tests": {},
        }

    total_tests = len(results)
    flaky_tests = {}
    for name, info in results.items():
        if isinstance(info, dict) and info.get("is_flaky"):
            flaky_tests[name] = info.get("pattern", "unknown")

    total_flaky = len(flaky_tests)
    flaky_rate = (total_flaky / total_tests) if total_tests else 0.0

    return {
        "total_tests": total_tests,
        "total_flaky": total_flaky,
        "flaky_rate": flaky_rate,
        "flaky_tests": flaky_tests,
    }
