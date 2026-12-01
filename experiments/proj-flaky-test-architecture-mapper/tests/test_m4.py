import sys
sys.path.insert(0, 'src')
from app.report_generator import generate_flaky_report

def test_generate_flaky_report():
    code = """
import time
def test_flaky():
    time.sleep(1)
    assert True
"""
    old_code = """
def test_flaky():
    assert True
"""
    
    report = generate_flaky_report(code, old_code)
    assert isinstance(report, dict)
    assert 'flakiness' in report
    assert 'coverage_delta' in report
    assert 'sequence_diagram' in report
    
    # Verify structure
    assert 'patterns' in report['flakiness']
    assert 'added_lines' in report['coverage_delta']
    assert '@startuml' in report['sequence_diagram']