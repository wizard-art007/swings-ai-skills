import sys
sys.path.insert(0, 'src')
from app.flaky_analyzer import analyze_flakiness

def test_analyze_flakiness():
    code = """
import time
def test_flaky():
    time.sleep(1)
    assert True
"""
    result = analyze_flakiness(code)
    assert isinstance(result, dict)
    assert 'patterns' in result
    assert any('sleep' in p for p in result['patterns'])
    
    clean_code = """
def test_stable():
    assert 1 == 1
"""
    result_clean = analyze_flakiness(clean_code)
    assert not any('sleep' in p for p in result_clean['patterns'])