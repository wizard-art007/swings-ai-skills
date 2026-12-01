import sys
sys.path.insert(0, 'src')
from app.flaky_detector import detect_flaky_patterns

def test_extra_flaky_detector_edge_cases():
    # Empty trace
    assert detect_flaky_patterns([]) == {}
    
    # Stable test trace
    stable_trace = [{'step': 'test_login', 'status': 'passed'}, {'step': 'test_login', 'status': 'passed'}]
    res_stable = detect_flaky_patterns(stable_trace)
    assert 'test_login' not in res_stable or res_stable.get('test_login', {}).get('flaky', False) is False

    # Mixed flaky trace
    trace = [{'step': 'test_auth', 'status': 'failed'}, {'step': 'test_auth', 'status': 'passed'}]
    res = detect_flaky_patterns(trace)
    assert 'test_auth' in res
    assert res['test_auth']['flaky'] is True
