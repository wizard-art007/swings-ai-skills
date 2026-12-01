"""Flaky coverage bridge module linking coverage delta analysis with flaky test reports."""

from vendor.sebastianbergmann_php_code_coverage.test_coverage_analyzer import calculate_delta


def assess_flaky_coverage_impact(flaky_report, new_code, old_code):
    """
    Assess risk level by integrating code coverage delta analysis with flaky test patterns.

    Args:
        flaky_report (dict): Report containing flaky test detection results.
        new_code (str): Updated source code snippet.
        old_code (str): Previous source code snippet.

    Returns:
        dict: Assessment report containing:
            - coverage_delta: Code coverage delta calculated between new and old code.
            - risk_level (str): 'HIGH', 'MEDIUM', or 'LOW'.
            - flaky_summary (dict): Map of flaky test IDs to test assessment summaries.
            - total_flaky (int): Total count of flaky tests assessed.
    """
    if not flaky_report:
        flaky_report = {}

    coverage_delta = calculate_delta(new_code, old_code)

    raw_flaky_tests = flaky_report.get("flaky_tests", {})
    flaky_summary = {}

    if isinstance(raw_flaky_tests, dict):
        for tid, details in raw_flaky_tests.items():
            if isinstance(details, dict):
                flaky_summary[tid] = dict(details)
            else:
                flaky_summary[tid] = {"pattern": str(details)}
    elif isinstance(raw_flaky_tests, list):
        for item in raw_flaky_tests:
            if isinstance(item, dict):
                tid = item.get("test_id", f"test_{len(flaky_summary)}")
                flaky_summary[tid] = dict(item)
            elif isinstance(item, str):
                flaky_summary[item] = {"test_id": item}

    total_flaky = flaky_report.get("total_flaky", len(flaky_summary))

    numeric_delta = 0.0
    if isinstance(coverage_delta, (int, float)):
        numeric_delta = float(coverage_delta)
    elif isinstance(coverage_delta, dict):
        numeric_delta = float(
            coverage_delta.get("delta", coverage_delta.get("coverage_delta", coverage_delta.get("diff", 0.0)))
        )

    if total_flaky == 0:
        if numeric_delta < -5.0:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
    elif total_flaky >= 3 or numeric_delta < -15.0:
        risk_level = "HIGH"
    elif total_flaky >= 1:
        has_retry = any(
            isinstance(v, dict) and v.get("pattern") == "retry_pass"
            for v in flaky_summary.values()
        )
        if has_retry or numeric_delta < 0:
            risk_level = "HIGH"
        else:
            risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "coverage_delta": coverage_delta,
        "risk_level": risk_level,
        "flaky_summary": flaky_summary,
        "total_flaky": total_flaky,
    }
