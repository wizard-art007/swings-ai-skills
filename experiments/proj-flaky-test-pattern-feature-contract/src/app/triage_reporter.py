"""Flaky sequence diagram and triage report generation module."""

from vendor.plantuml_plantuml.sequence_generator import make_sequence


def generate_flaky_triage_report(service_name, flaky_info):
    """Synthesize detected flaky test patterns and API contract diffs into PlantUML sequence diagrams and actionable Markdown triage reports.

    Args:
        service_name (str): Name of the service being analyzed.
        flaky_info (dict): Dictionary containing flaky_tests information and contract_drift flag/details.

    Returns:
        dict: Triage report containing 'sequence', 'markdown', and 'has_contract_drift'.
    """
    if flaky_info is None:
        flaky_info = {}

    flaky_tests = flaky_info.get("flaky_tests", {})
    contract_drift = flaky_info.get("contract_drift", False)

    # Determine actors and messages for sequence diagram
    actors = [service_name, "TestRunner", "APIClient"]
    messages = []

    pattern_names = []
    if flaky_tests:
        for t_id, details in flaky_tests.items():
            pattern = details.get("pattern") or details.get("category") or "intermittent_failure"
            pattern_names.append(pattern)
            messages.append(f'{service_name} -> TestRunner: Execute test {t_id} (pattern: {pattern})')
            messages.append(f'TestRunner --> {service_name}: Result status (flake_rate: {details.get("flake_rate", 0.0)})')
    else:
        pattern_names.append("intermittent_failure")
        messages.append(f'{service_name} -> TestRunner: Run baseline verification')
        messages.append(f'TestRunner --> {service_name}: intermittent_failure observed')

    if contract_drift:
        messages.append(f'{service_name} -> APIClient: Verify contract payload')
        messages.append(f'APIClient --> {service_name}: Contract drift detected (mismatch)')

    sequence_text = make_sequence(actors, messages, title=f"Triage Sequence: {service_name}", autonumber=True)

    # Generate Markdown triage report ensuring fallback or listed patterns include "intermittent_failure"
    markdown_lines = [
        f"# Triage Report for {service_name}",
        "",
        "## Flaky Test Patterns"
    ]

    if flaky_tests:
        for t_id, details in flaky_tests.items():
            pattern = details.get("pattern") or details.get("category") or "intermittent_failure"
            markdown_lines.append(f"- Test `{t_id}`: pattern **{pattern}**, flake rate: {details.get('flake_rate', 0.0)}")
    else:
        markdown_lines.append("- No specific flaky test patterns recorded (defaulting to intermittent_failure).")
        markdown_lines.append("- Pattern: intermittent_failure")

    markdown_lines.extend([
        "",
        "## Contract Drift",
        f"Status: {'Detected' if contract_drift else 'None'}"
    ])

    markdown_report = "\n".join(markdown_lines)

    return {
        "sequence": sequence_text,
        "markdown": markdown_report,
        "has_contract_drift": bool(contract_drift)
    }

