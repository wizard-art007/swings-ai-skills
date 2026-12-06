import sys
sys.path.insert(0, 'src')
from app.flaky_analyzer import analyze_test_flakiness

def test_analyze_test_flakiness():
    run_logs = [
        '[INFO] Running Test: Fetch user profile - PASS',
        '[ERROR] Running Test: Fetch user profile - FAIL: timeout',
        '[INFO] Running Test: Fetch user profile - PASS'
    ]
    execution_results = {
        'Fetch user profile': ['PASS', 'FAIL', 'PASS'],
        'Health Check': ['PASS', 'PASS', 'PASS']
    }
    result = analyze_test_flakiness(execution_results, run_logs)
    assert 'flaky_tests' in result
    assert 'Fetch user profile' in result['flaky_tests']
    assert '@startuml' in result['puml_diagram']
