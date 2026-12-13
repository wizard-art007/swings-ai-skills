"""Flaky Test Pattern Detector tool."""

import re
from typing import Dict, Any, List


def detect_patterns(log_path: str) -> Dict[str, Any]:
    """Detect flaky test patterns from a test run log file."""
    try:
        with open(log_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception:
        content = ""

    flaky_tests = set()
    lines = content.splitlines()

    # Track failed tests and subsequent passes or retries
    failed_tests = set()
    for line in lines:
        line_str = line.strip()
        # Look for failures like: test_payment.py::test_checkout FAILED (Timeout)
        fail_match = re.search(r"([\w\.\:]+)\s+FAILED", line_str)
        if fail_match:
            failed_tests.add(fail_match.group(1))

        # Look for passes or retries for previously failed tests
        pass_match = re.search(r"([\w\.\:]+)\s+PASSED", line_str)
        if pass_match:
            t_name = pass_match.group(1)
            if t_name in failed_tests or "Retry" in line_str or "retry" in line_str:
                flaky_tests.add(t_name)

    return {
        "flaky_tests": list(flaky_tests)
    }
