from app.flaky_analyzer import analyze_flakiness
from app.coverage_delta import calculate_test_coverage_delta
from app.sequence_mapper import generate_flaky_sequence


def generate_flaky_report(code: str, old_code: str = "") -> dict:
    """
    Combine flakiness analysis, coverage delta, and sequence diagram generation into a single report
    function that outputs a JSON-serializable dictionary containing all insights.
    """
    flakiness = analyze_flakiness(code)
    coverage_delta = calculate_test_coverage_delta(old_code, code)
    sequence_diagram = generate_flaky_sequence(flakiness)

    return {
        'flakiness': flakiness,
        'coverage_delta': coverage_delta,
        'sequence_diagram': sequence_diagram
    }
