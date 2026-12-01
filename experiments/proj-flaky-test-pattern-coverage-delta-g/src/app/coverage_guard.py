from vendor.sebastianbergmann_php_code_coverage.test_coverage_analyzer import calculate_delta

def check_coverage(new_code, old_code):
    """
    Calculate code coverage delta between old and new code snippets.
    Returns a dictionary structure containing the delta or wrapper result.
    """
    delta = calculate_delta(new_code, old_code)
    if isinstance(delta, dict):
        return delta
    return {
        'delta': delta,
        'new_code': new_code,
        'old_code': old_code,
        'status': 'calculated'
    }
