"""Flaky test pattern classification and Karate feature parsing module."""

from vendor.karatelabs_karate.karate_sim import parse_karate_feature


def _extract_scenarios(parsed):
    """Extract scenario dictionaries from parsed Karate feature object or structure."""
    if parsed is None:
        return []
    if hasattr(parsed, "scenarios"):
        sc_list = parsed.scenarios
    elif isinstance(parsed, dict) and "scenarios" in parsed:
        sc_list = parsed["scenarios"]
    elif isinstance(parsed, (list, tuple)):
        sc_list = parsed
    else:
        sc_list = [parsed]

    out = []
    for sc in sc_list:
        if isinstance(sc, dict):
            out.append(sc)
        else:
            sc_dict = {}
            if hasattr(sc, "name"):
                sc_dict["name"] = sc.name
            elif hasattr(sc, "title"):
                sc_dict["name"] = sc.title

            if hasattr(sc, "steps"):
                sc_dict["steps"] = getattr(sc, "steps")
            if hasattr(sc, "tags"):
                sc_dict["tags"] = getattr(sc, "tags")

            if hasattr(sc, "to_dict") and callable(sc.to_dict):
                try:
                    sc_dict = sc.to_dict()
                except Exception:
                    pass
            out.append(sc_dict)
    return out


def classify_flaky_pattern(runs):
    """Categorize intermittent failure pattern based on run history logs."""
    error_msgs = []
    for r in runs:
        err = r.get("error") or r.get("message") or r.get("traceback") or ""
        if err:
            error_msgs.append(str(err).lower())

    combined_err = " ".join(error_msgs)

    if any(kw in combined_err for kw in ["timeout", "timed out", "latency", "delay", "deadline"]):
        return "timing_async"
    if any(kw in combined_err for kw in ["schema", "contract", "json", "unexpected key", "missing field"]):
        return "contract_drift"
    if any(kw in combined_err for kw in ["order", "dependency", "state", "cleanup"]):
        return "order_dependency"

    return "intermittent_failure"


def analyze_flaky_tests(history, feature_dsl=None):
    """Analyze execution history for flaky tests and parse Karate feature DSL.

    Args:
        history (list[dict]): Test execution logs with test_id and status.
        feature_dsl (str, optional): Karate DSL feature content.

    Returns:
        dict: Report containing flaky test metrics and parsed feature scenarios.
    """
    if history is None:
        history = []

    test_groups = {}
    for entry in history:
        t_id = entry.get("test_id") or entry.get("id") or entry.get("name")
        if not t_id:
            continue
        if t_id not in test_groups:
            test_groups[t_id] = []
        test_groups[t_id].append(entry)

    flaky_tests = {}
    for t_id, runs in test_groups.items():
        total_runs = len(runs)
        if total_runs == 0:
            continue

        pass_count = 0
        fail_count = 0
        for r in runs:
            st = str(r.get("status", "")).lower()
            if st in ("pass", "passed", "ok", "success"):
                pass_count += 1
            else:
                fail_count += 1

        if pass_count > 0 and fail_count > 0:
            flake_rate = fail_count / total_runs
            category = classify_flaky_pattern(runs)
            flaky_tests[t_id] = {
                "flake_rate": flake_rate,
                "total_runs": total_runs,
                "pass_count": pass_count,
                "fail_count": fail_count,
                "category": category,
                "history": runs,
            }

    scenarios = []
    if feature_dsl and feature_dsl.strip():
        try:
            parsed_feature = parse_karate_feature(feature_dsl)
            scenarios = _extract_scenarios(parsed_feature)
        except Exception:
            scenarios = []

    return {
        "flaky_count": len(flaky_tests),
        "flaky_tests": flaky_tests,
        "scenarios": scenarios,
        "total_tests": len(test_groups),
        "total_runs": len(history),
    }
