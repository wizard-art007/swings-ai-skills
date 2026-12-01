import difflib
from vendor.sebastianbergmann_php_code_coverage.test_coverage_analyzer import calculate_delta


def calculate_test_coverage_delta(old_code: str, new_code: str) -> dict:
    """
    Calculate the coverage delta between a stable (old) version and a flaky (new) version of a test,
    highlighting lines that are added, removed, or inconsistently covered.
    """
    try:
        res = calculate_delta(new_code, old_code)
    except Exception:
        res = None

    if isinstance(res, dict):
        result = dict(res)
    else:
        result = {}

    if 'added_lines' not in result:
        result['added_lines'] = []
    if 'removed_lines' not in result:
        result['removed_lines'] = []

    # Fallback line diffing if vendor result does not contain added_lines for non-identical code
    if not result['added_lines'] and old_code != new_code:
        old_lines = old_code.splitlines()
        new_lines = new_code.splitlines()
        matcher = difflib.SequenceMatcher(None, old_lines, new_lines)
        added = []
        removed = []
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag in ('insert', 'replace'):
                for idx in range(j1, j2):
                    added.append({'line': idx + 1, 'content': new_lines[idx]})
            if tag in ('delete', 'replace'):
                for idx in range(i1, i2):
                    removed.append({'line': idx + 1, 'content': old_lines[idx]})
        if added:
            result['added_lines'] = added
        if removed and not result['removed_lines']:
            result['removed_lines'] = removed

    if 'delta_summary' not in result:
        result['delta_summary'] = {
            'added_count': len(result['added_lines']),
            'removed_count': len(result['removed_lines']),
            'is_different': old_code != new_code
        }

    return result
