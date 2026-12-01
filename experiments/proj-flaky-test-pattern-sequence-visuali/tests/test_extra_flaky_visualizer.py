import sys
sys.path.insert(0, 'src')
from app.flaky_visualizer import parse_flaky_records, generate_flaky_sequence

def test_parse_flaky_records_extra():
    feature_text = """
    Feature: Flaky test detection
    Scenario: Network timeout
      * match status == 200
    """
    records = parse_flaky_records(feature_text)
    assert len(records) > 0
    assert "Network timeout" in records[0]

def test_generate_flaky_sequence_extra():
    actors = ['Client', 'Server']
    messages = ['Client -> Server: request', 'Server --> Client: 500 Error']
    puml = generate_flaky_sequence(actors, messages, title='Flaky Error Trace', autonumber=True)
    assert '@startuml' in puml
    assert '@enduml' in puml
    assert 'Client' in puml
    assert 'Server' in puml
