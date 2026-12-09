"""Coverage Delta Calculator and ERD Generator Wrapper.

Calculates code coverage changes between old and new code snippets by
delegating to the vendored coverage analyzer skill, and generates Entity
Relationship Diagrams from prompts by delegating to the vendored ERD
generator skill.
"""

from vendor.sebastianbergmann_php_code_coverage.test_coverage_analyzer import calculate_delta
from vendor.drawdb_io_drawdb.erd_generator import generate_erd


def analyze_coverage(new_code, old_code):
    """Analyze coverage delta between new and old code snippets.

    Args:
        new_code: The new code snippet as a string.
        old_code: The old code snippet as a string.

    Returns:
        A dict describing the coverage delta.
    """
    # Defensive handling for None inputs
    if new_code is None:
        new_code = ''
    if old_code is None:
        old_code = ''

    # Ensure inputs are strings
    if not isinstance(new_code, str):
        new_code = str(new_code)
    if not isinstance(old_code, str):
        old_code = str(old_code)

    result = calculate_delta(new_code, old_code)

    # Ensure the result is a dict as required by the acceptance test
    if result is None:
        result = {}
    elif not isinstance(result, dict):
        result = {'delta': result}

    return result


def generate_schema(prompt):
    """Generate an Entity Relationship Diagram from a prompt.

    Args:
        prompt: A string describing the database schema (e.g., 'Table users { id int }').

    Returns:
        A string containing the generated ERD diagram.
    """
    # Defensive handling for None inputs
    if prompt is None:
        prompt = ''

    # Ensure input is a string
    if not isinstance(prompt, str):
        prompt = str(prompt)

    result = generate_erd(prompt)

    # Ensure the result is a string as required by the acceptance test
    if result is None:
        result = ''
    elif not isinstance(result, str):
        result = str(result)

    return result


def build_quality_report(new_code, old_code, prompt):
    """Produce a consolidated health report combining coverage delta and entity schema.

    Args:
        new_code: The new code snippet as a string.
        old_code: The old code snippet as a string.
        prompt: A string describing the database schema.

    Returns:
        A dict with 'coverage' and 'schema' keys containing the respective results.
    """
    # Defensive handling for None inputs
    if new_code is None:
        new_code = ''
    if old_code is None:
        old_code = ''
    if prompt is None:
        prompt = ''

    # Ensure inputs are strings
    if not isinstance(new_code, str):
        new_code = str(new_code)
    if not isinstance(old_code, str):
        old_code = str(old_code)
    if not isinstance(prompt, str):
        prompt = str(prompt)

    coverage = analyze_coverage(new_code, old_code)
    schema = generate_schema(prompt)

    return {
        'coverage': coverage,
        'schema': schema,
    }

