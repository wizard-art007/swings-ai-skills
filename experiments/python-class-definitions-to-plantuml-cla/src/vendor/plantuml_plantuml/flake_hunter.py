"""Flake Hunter module for detecting flaky test patterns and generating sequence diagrams."""

from typing import List, Dict, Any, Union


def detect_flakiness(results: Union[List[bool], List[str], List[Dict[str, Any]], Dict[str, Any], List[str]]) -> bool:
    """Detect whether test executions exhibit flakiness.

    Accepts lists of booleans (True for pass, False for fail), lists of strings,
    dictionaries, or log lines, and returns True if flakiness is detected.
    """
    if isinstance(results, dict):
        # If it's a dict of test outcomes
        for test_name, details in results.items():
            if isinstance(details, dict):
                if details.get("flaky"):
                    return True
                outcomes = details.get("outcomes", [])
                if any(isinstance(o, bool) and not o for o in outcomes) and any(isinstance(o, bool) and o for o in outcomes):
                    return True
                if len(set(outcomes)) > 1:
                    return True
            elif isinstance(details, list):
                has_pass = any(x is True or (isinstance(x, str) and x.upper() in ('PASS', 'PASSED', 'SUCCESS')) for x in details)
                has_fail = any(x is False or (isinstance(x, str) and x.upper() in ('FAIL', 'FAILED', 'TIMEOUT', 'ERROR', 'CRASH')) for x in details)
                if has_pass and has_fail:
                    return True
        return False

    if isinstance(results, list):
        if not results:
            return False
        # Check if it's a list of booleans
        if all(isinstance(x, bool) for x in results):
            has_pass = any(results)
            has_fail = not all(results)
            # Flaky if there are both passes and fails, or if explicitly mixed
            return has_pass and has_fail
        
        # Check if it's a list of strings (logs or status words)
        if all(isinstance(x, str) for x in results):
            # Could be log lines or status strings
            if any(" " in x for x in results):
                # Log lines
                passes = 0
                fails = 0
                for line in results:
                    upper_line = line.upper()
                    if 'PASS' in upper_line or 'SUCCESS' in upper_line:
                        passes += 1
                    if 'FAIL' in upper_line or 'ERROR' in upper_line or 'TIMEOUT' in upper_line or 'CRASH' in upper_line:
                        fails += 1
                return passes > 0 and fails > 0
            else:
                # Status list like ['PASS', 'FAIL', 'PASS']
                upper_statuses = [s.upper() for s in results]
                has_pass = any(s in ('PASS', 'PASSED', 'SUCCESS', 'TRUE') for s in upper_statuses)
                has_fail = any(s in ('FAIL', 'FAILED', 'TIMEOUT', 'ERROR', 'CRASH', 'FALSE') for s in upper_statuses)
                return has_pass and has_fail

    return False


def detect_flaky_patterns(logs: List[str]) -> Dict[str, Dict[str, Any]]:
    """Parse input execution logs for intermittent test failure patterns."""
    test_outcomes: Dict[str, List[str]] = {}

    for line in logs:
        parts = line.strip().split()
        if len(parts) >= 2:
            test_name = parts[0]
            status = parts[1].upper()
            if test_name not in test_outcomes:
                test_outcomes[test_name] = []
            test_outcomes[test_name].append(status)

    result: Dict[str, Dict[str, Any]] = {}
    for test_name, outcomes in test_outcomes.items():
        has_passed = any(status in ('PASSED', 'PASS', 'SUCCESS') for status in outcomes)
        has_failed = any(status in ('FAILED', 'FAIL', 'TIMEOUT', 'ERROR', 'CRASH') for status in outcomes)

        is_flaky = (has_passed and has_failed) or (len(set(outcomes)) > 1)

        result[test_name] = {
            'flaky': is_flaky,
            'outcomes': outcomes
        }

    return result


def generate_flake_sequence(analysis: Dict[str, Any], title: str = "Flaky Test Sequence Path") -> str:
    """Generate PlantUML sequence diagram for flaky tests."""
    actors: List[str] = ["TestRunner"]
    messages: List[tuple] = []

    flaky_tests = {
        name: details
        for name, details in analysis.items()
        if isinstance(details, dict) and (details.get("flaky") or "reason" in details or "outcomes" in details)
    }

    if not flaky_tests:
        flaky_tests = analysis

    for test_name, details in flaky_tests.items():
        if test_name not in actors:
            actors.append(test_name)

        reason = "intermittent failure"
        if isinstance(details, dict):
            if "reason" in details:
                reason = details["reason"]
            elif "outcomes" in details:
                reason = f"outcomes: {details['outcomes']}"

        messages.append(("TestRunner", test_name, "Execute Test"))
        messages.append((test_name, "TestRunner", f"FAIL ({reason})"))

    puml_lines = ["@startuml", f"title {title}", "actor TestRunner"]
    for actor in actors[1:]:
        puml_lines.append(f"participant \"{actor}\" as {actor}")

    for src, dst, msg in messages:
        puml_lines.append(f"{src} -> {dst}: {msg}")

    puml_lines.append("@enduml")
    return "\n".join(puml_lines)
