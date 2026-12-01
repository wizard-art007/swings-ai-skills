import sys
sys.path.insert(0, 'src')
from app.trace_diagrammer import generate_trace_sequence_diagram

def test_generate_trace_sequence_diagram():
    trace_steps = ['Client sends request to Router', 'Router forwards task to QA Agent']
    res = generate_trace_sequence_diagram(trace_steps, title='Test Execution')
    assert 'summary' in res
    assert 'diagram' in res
    assert '@startuml' in res['diagram']
