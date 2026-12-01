import sys
sys.path.insert(0, 'src')
from app.flaky_detector import detect_flaky_patterns

def test_flaky_detector():
    trace = [{'step': 'test_auth', 'status': 'failed'}, {'step': 'test_auth', 'status': 'passed'}]
    res = detect_flaky_patterns(trace)
    assert 'test_auth' in res