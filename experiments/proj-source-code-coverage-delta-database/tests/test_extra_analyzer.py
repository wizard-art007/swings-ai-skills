"""Extra tests for the coverage delta analyzer."""

import sys
sys.path.insert(0, 'src')
from app.analyzer import analyze_coverage


def test_analyze_coverage_returns_dict():
    old = 'def foo():\n    return 1'
    new = 'def foo():\n    return 1\ndef bar():\n    return 2'
    res = analyze_coverage(new, old)
    assert isinstance(res, dict)


def test_analyze_coverage_empty_inputs():
    res = analyze_coverage('', '')
    assert isinstance(res, dict)


def test_analyze_coverage_none_inputs():
    res = analyze_coverage(None, None)
    assert isinstance(res, dict)


def test_analyze_coverage_same_code():
    code = 'def foo():\n    return 1'
    res = analyze_coverage(code, code)
    assert isinstance(res, dict)


def test_analyze_coverage_non_string_input():
    res = analyze_coverage(123, 456)
    assert isinstance(res, dict)
