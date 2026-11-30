import sys
sys.path.insert(0, 'src')
from app.sequence_mapper import generate_flaky_sequence

def test_generate_flaky_sequence():
    flaky_report = {
        'patterns': ['sleep', 'network'],
        'actors': ['Test', 'API'],
        'messages': [
            {'from': 'Test', 'to': 'API', 'text': 'Request'},
            {'from': 'API', 'to': 'Test', 'text': 'Response (delayed)'}
        ]
    }
    
    puml = generate_flaky_sequence(flaky_report)
    assert isinstance(puml, str)
    assert '@startuml' in puml
    assert 'participant' in puml
    assert 'Test' in puml
    assert 'API' in puml
    assert 'Request' in puml