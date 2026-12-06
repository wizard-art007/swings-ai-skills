"""
Multi-Run Flaky Pattern Diagnostic Engine.

Analyzes execution logs and multi-run test results across Karate test iterations
to identify intermittent flaky failures and generate visual diagrams.
"""

from vendor.plantuml_plantuml.flake_hunter import (
    detect_flakiness,
    detect_flaky_patterns,
    generate_flake_sequence,
)


def analyze_test_flakiness(execution_results, run_logs):
    """
    Analyze multi-run test execution results and logs to identify flaky tests
    and generate a PlantUML sequence diagram visualizing the flaky patterns.

    Args:
        execution_results: dict mapping test name -> list of run outcomes
                           (e.g., {'Test A': ['PASS', 'FAIL', 'PASS']})
        run_logs: list of log line strings from test execution

    Returns:
        dict with keys:
            - 'flaky_tests': list of test names that exhibited flaky behavior
            - 'puml_diagram': PlantUML sequence diagram source string
            - 'total_tests': total number of tests analyzed
            - 'flaky_count': number of flaky tests detected
            - 'details': dict with per-test analysis details
    """
    # Defensive handling of empty/invalid inputs
    if not execution_results or not isinstance(execution_results, dict):
        execution_results = {}

    if not run_logs or not isinstance(run_logs, list):
        run_logs = []

    # Identify flaky tests from execution_results
    # A test is flaky if it has at least one PASS and at least one FAIL
    flaky_tests = []
    details = {}

    for test_name, outcomes in execution_results.items():
        if not isinstance(outcomes, list):
            outcomes = [outcomes] if outcomes else []

        # Normalize outcomes to uppercase strings
        normalized = [str(o).upper() for o in outcomes if o is not None]

        has_pass = any(o == 'PASS' for o in normalized)
        has_fail = any(o == 'FAIL' for o in normalized)

        is_flaky = has_pass and has_fail

        if is_flaky:
            flaky_tests.append(test_name)

        details[test_name] = {
            'outcomes': normalized,
            'has_pass': has_pass,
            'has_fail': has_fail,
            'is_flaky': is_flaky,
            'run_count': len(normalized),
        }

    # Also detect flaky patterns from raw logs using vendor tool
    log_flaky_patterns = []
    if run_logs:
        try:
            log_flaky_patterns = detect_flaky_patterns(run_logs)
        except Exception:
            log_flaky_patterns = []

    # Merge: any test detected as flaky from logs but not in execution_results
    # should also be considered flaky if it appears in execution_results
    # (we only report tests we have data for in execution_results)

    # Generate PlantUML sequence diagram
    puml_diagram = _generate_puml_diagram(flaky_tests, details, run_logs)

    return {
        'flaky_tests': flaky_tests,
        'puml_diagram': puml_diagram,
        'total_tests': len(execution_results),
        'flaky_count': len(flaky_tests),
        'details': details,
        'log_flaky_patterns': log_flaky_patterns,
    }


def _generate_puml_diagram(flaky_tests, details, run_logs):
    """
    Generate a PlantUML sequence diagram showing the flaky test execution pattern.

    Args:
        flaky_tests: list of flaky test names
        details: dict with per-test analysis details
        run_logs: list of log line strings

    Returns:
        PlantUML sequence diagram source string
    """
    if not flaky_tests:
        # No flaky tests: return a minimal valid PlantUML diagram
        return (
            "@startuml\n"
            "title Flaky Test Analysis - No Flaky Tests Detected\n"
            "participant TestRunner\n"
            "TestRunner -> TestRunner: All tests stable\n"
            "@enduml"
        )

    # Build the sequence diagram using vendor tool where possible
    # Format: use whole-string labels, not character iteration
    title = "Flaky Test Execution Pattern"

    # Build actors and messages for the sequence diagram
    actors = ["TestRunner"]
    for test_name in flaky_tests:
        actors.append(test_name)

    messages = []
    for test_name in flaky_tests:
        test_detail = details.get(test_name, {})
        outcomes = test_detail.get('outcomes', [])
        run_count = test_detail.get('run_count', len(outcomes))

        # Create a summary label for this test's execution pattern
        pattern_str = " -> ".join(outcomes) if outcomes else "No data"
        messages.append((
            "TestRunner",
            test_name,
            "Execute ({} runs): {}".format(run_count, pattern_str)
        ))

    # Try to use vendor generate_flake_sequence if it works with our data
    try:
        analysis = {
            'flaky_tests': flaky_tests,
            'details': details,
        }
        puml = generate_flake_sequence(analysis, title)
        if puml and '@startuml' in puml:
            return puml
    except Exception:
        pass

    # Fallback: manually construct a valid PlantUML sequence diagram
    lines = []
    lines.append("@startuml")
    lines.append("title {}".format(title))
    lines.append("autonumber")

    # Declare participants
    lines.append("participant TestRunner")
    for test_name in flaky_tests:
        lines.append("participant \"{}\" as {}".format(
            test_name, _sanitize_alias(test_name)
        ))

    # Add sequence messages
    for test_name in flaky_tests:
        test_detail = details.get(test_name, {})
        outcomes = test_detail.get('outcomes', [])
        run_count = test_detail.get('run_count', len(outcomes))
        pattern_str = " -> ".join(outcomes) if outcomes else "No data"

        alias = _sanitize_alias(test_name)
        lines.append("TestRunner -> {}: Execute ({} runs): {}".format(
            alias, run_count, pattern_str
        ))
        lines.append("{} --> TestRunner: Result: {}".format(
            alias, "FLAKY"
        ))

    lines.append("@enduml")

    return "\n".join(lines)


def _sanitize_alias(name):
    """
    Convert a test name into a valid PlantUML alias identifier.
    Replaces spaces and special characters with underscores.
    """
    if not name or not isinstance(name, str):
        return "test"
    alias = name.strip()
    # Replace non-alphanumeric characters with underscores
    cleaned = []
    for ch in alias:
        if ch.isalnum():
            cleaned.append(ch)
        else:
            cleaned.append('_')
    result = ''.join(cleaned)
    # Ensure it doesn't start with a digit
    if result and result[0].isdigit():
        result = 't_' + result
    if not result:
        result = 'test'
    return result

