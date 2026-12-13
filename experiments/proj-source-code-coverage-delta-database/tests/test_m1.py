import sys
sys.path.insert(0, 'src')
from app.analyzer import analyze_coverage

def test_coverage_delta():
    old = 'def foo():\n    return 1'
    new = 'def foo():\n    return 1\ndef bar():\n    return 2'
    res = analyze_coverage(new, old)
    assert isinstance(res, dict)