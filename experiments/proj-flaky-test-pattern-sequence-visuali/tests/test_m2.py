import sys
sys.path.insert(0, 'src')
from app.flaky_visualizer import generate_flaky_sequence

def test_generate_flaky_sequence():
    actors = ['TestRunner', 'FlakyService']
    messages = ['TestRunner -> FlakyService: invoke()', 'FlakyService --> TestRunner: timeout']
    puml = generate_flaky_sequence(actors, messages, 'Flaky Run', True)
    assert 'plantuml' in puml.lower() or 'actor' in puml.lower() or 'autonumber' in puml