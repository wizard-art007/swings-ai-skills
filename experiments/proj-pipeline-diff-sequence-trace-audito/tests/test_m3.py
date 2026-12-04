import sys
sys.path.insert(0, 'src')
from app.pipeline_mapper import generate_sequence_trace

def test_generate_sequence_trace():
    steps = ["Validate", "Deploy", "Notify"]
    puml = generate_sequence_trace(steps)
    assert puml.startswith('@startuml')
    assert 'participant' in puml
    assert 'Validate' in puml
    assert 'Deploy' in puml
