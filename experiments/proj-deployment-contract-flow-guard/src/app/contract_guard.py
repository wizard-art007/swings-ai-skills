"""API Contract Validation using Karate-style fuzzy matching.

This module validates an actual API response against an expected contract
that may contain Karate fuzzy markers (e.g. ``"?"`` for any value).

It builds on the vendored Karate simulation skill
(``vendor.karatelabs_karate.karate_sim.match_pattern``) for the core fuzzy
matching, and the vendored drawio skill (``sanitize_id``) to build stable,
readable JSON-path labels for any reported mismatches.
"""

from vendor.karatelabs_karate.karate_sim import match_pattern
from vendor.agents365_ai_drawio_skill.diagram_helper import sanitize_id


def _is_dict(value):
    """Return True if value is a mapping (dict)."""
    return isinstance(value, dict)


def _is_list(value):
    """Return True if value is a list or tuple."""
    return isinstance(value, (list, tuple))


def _is_scalar(value):
    """Return True for primitive (non-container) values."""
    return not _is_dict(value) and not _is_list(value)


def _is_karate_wildcard(value):
    """Return True if value is a Karate fuzzy wildcard marker.

    The primary marker is the string ``"?"`` (matches any value).
    """
    return isinstance(value, str) and value == "?"


def _path_label(path):
    """Build a stable, readable label for a JSON path.

    Uses the vendored ``sanitize_id`` helper so each path segment is a
    clean identifier, joined with dots (e.g. ``data.id``).
    """
    if not path:
        return "$"
    parts = [sanitize_id(str(segment)) for segment in path]
    return ".".join(parts)


def _collect_mismatches(actual, expected, path):
    """Recursively collect mismatch descriptions between actual and expected.

    A mismatch is recorded when:
      * the expected value is a concrete (non-wildcard) scalar that differs
        from the actual value, or
      * the structural type (dict vs list vs scalar) differs, or
      * a key present in expected is missing from actual.

    Wildcard markers (``"?"``) in the expected contract never produce a
    mismatch.
    """
    mismatches = []

    # A wildcard in the expected contract matches anything.
    if _is_karate_wildcard(expected):
        return mismatches

    # Both are mappings: compare key by key.
    if _is_dict(expected) and _is_dict(actual):
        for key in expected:
            child_path = path + [key]
            if key not in actual:
                mismatches.append({
                    "path": _path_label(child_path),
                    "expected": expected[key],
                    "actual": None,
                    "reason": "missing key",
                })
            else:
                mismatches.extend(
                    _collect_mismatches(actual[key], expected[key], child_path)
                )
        return mismatches

    # Both are sequences: compare element by element.
    if _is_list(expected) and _is_list(actual):
        for index in range(len(expected)):
            child_path = path + [index]
            if index >= len(actual):
                mismatches.append({
                    "path": _path_label(child_path),
                    "expected": expected[index],
                    "actual": None,
                    "reason": "missing element",
                })
            else:
                mismatches.extend(
                    _collect_mismatches(actual[index], expected[index], child_path)
                )
        return mismatches

    # Structural type mismatch (dict vs list vs scalar).
    if _is_dict(expected) != _is_dict(actual) or _is_list(expected) != _is_list(actual):
        mismatches.append({
            "path": _path_label(path),
            "expected": expected,
            "actual": actual,
            "reason": "type mismatch",
        })
        return mismatches

    # Scalar comparison: a concrete expected value must equal the actual value.
    if expected != actual:
        mismatches.append({
            "path": _path_label(path),
            "expected": expected,
            "actual": actual,
            "reason": "value mismatch",
        })

    return mismatches


def validate_contract(actual, expected):
    """Validate an actual API response against an expected contract.

    Parameters
    ----------
    actual:
        The actual API response (typically a dict).
    expected:
        The expected contract. May contain Karate fuzzy markers such as
        ``"?"`` to match any value at that position.

    Returns
    -------
    dict
        ``{"valid": bool, "mismatches": list[dict]}`` where each mismatch
        entry has ``path``, ``expected``, ``actual`` and ``reason`` keys.
    """
    # Core fuzzy match via the vendored Karate simulation skill.
    try:
        match_result = match_pattern(actual, expected)
    except Exception:
        match_result = None

    # Determine validity from the skill result when available, otherwise
    # fall back to the structural comparison below.
    if isinstance(match_result, dict):
        valid = bool(match_result.get("match", match_result.get("valid", False)))
    elif isinstance(match_result, bool):
        valid = match_result
    else:
        valid = None

    # Collect detailed mismatches for reporting.
    mismatches = _collect_mismatches(actual, expected, [])

    # If the skill gave a definitive answer, trust it for the boolean flag.
    if valid is None:
        valid = len(mismatches) == 0

    # Keep the boolean flag and the mismatch list consistent: a contract is
    # valid only when there are no mismatches.
    if valid and mismatches:
        valid = False
    if not valid and not mismatches:
        # The skill reported a mismatch we could not localize; surface a
        # top-level entry so the result is never silently "valid".
        mismatches.append({
            "path": "$",
            "expected": expected,
            "actual": actual,
            "reason": "fuzzy match failed",
        })
        valid = False

    return {"valid": valid, "mismatches": mismatches}
