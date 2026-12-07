"""Flaky Test Pattern Detector module.

Detects flaky test patterns from a list of test execution entries.

Only the Python standard library is used. No network, subprocess, or
file-deletion operations are performed.
"""


def _normalize_status(status):
    """
    Normalize test outcome status strings to a canonical form.

    Returns 'passed', 'failed', 'skipped', or string representation of unknown status.
    """
    if status is None:
        return "unknown"
    if isinstance(status, bool):
        return "passed" if status else "failed"
    s = str(status).strip().lower()
    if s in ("passed", "pass", "success", "succeeded", "ok", "true", "1") or s.startswith("pass"):
        return "passed"
    if s in ("failed", "fail", "failure", "error", "err", "false", "0") or s.startswith("fail") or s.startswith("err"):
        return "failed"
    if s in ("skipped", "skip", "disabled") or s.startswith("skip"):
        return "skipped"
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
    if not history or not isinstance(history, list):
        return {}

    tests = {}
    for entry in history:
        if not isinstance(entry, dict):
            continue

        test_name = None
        for key in ("test_name", "test_id", "name", "id"):
            val = entry.get(key)
            if val is not None and str(val).strip() != "":
                test_name = str(val)
                break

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
            raw_status = None
            for key in ("status", "outcome", "result"):
                if key in entry and entry[key] is not None:
                    raw_status = entry[key]
                    break

            status = _normalize_status(raw_status)

            run_id = None
            for key in ("run_id", "commit_id", "build_id", "job_id", "execution_id"):
                if key in entry and entry[key] is not None:
                    run_id = str(entry[key])
                    break

            if run_id is None:
                run_id = "default_run"

            attempt_raw = entry.get("attempt", 1)
            try:
                attempt = int(attempt_raw)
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

        # Check for retry passed within any single run
        for r_id, run_entries in by_run.items():
            failed_attempts = [e["attempt"] for e in run_entries if e["status"] == "failed"]
            passed_attempts = [e["attempt"] for e in run_entries if e["status"] == "passed"]

            if failed_attempts and passed_attempts:
                if max(passed_attempts) > min(failed_attempts) or len(run_entries) > 1:
                    is_retry_passed = True
                    break

        # Check across runs if not retry passed
        if not is_retry_passed and len(by_run) > 1:
            run_outcomes = set()
            for r_id, run_entries in by_run.items():
                outcomes_in_run = set(e["status"] for e in run_entries)
                if "passed" in outcomes_in_run:
                    run_outcomes.add("passed")
                elif "failed" in outcomes_in_run:
                    run_outcomes.add("failed")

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
    """Produce a compact summary of detection results."""
    if not results or not isinstance(results, dict):
        return {
            "total_tests": 0,
            "flaky_tests": 0,
            "flaky_rate": 0.0,
            "patterns": {},
        }

    total = len(results)
    flaky_count = sum(1 for r in results.values() if isinstance(r, dict) and r.get("is_flaky"))
    patterns = {}
    for r in results.values():
        if isinstance(r, dict):
            p = r.get("pattern", "unknown")
            patterns[p] = patterns.get(p, 0) + 1

    flaky_rate = round(flaky_count / total, 4) if total > 0 else 0.0

    return {
        "total_tests": total,
        "flaky_tests": flaky_count,
        "flaky_rate": flaky_rate,
        "patterns": patterns,
    }


"""Patch for flaky_test_detector to enhance status normalization and flaky pattern detection."""
