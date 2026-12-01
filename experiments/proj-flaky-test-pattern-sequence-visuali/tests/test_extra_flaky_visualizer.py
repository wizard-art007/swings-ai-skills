import sys
sys.path.insert(0, 'src')
from app.flaky_visualizer import parse_flaky_records

def test_parse_flaky_records_empty():
    assert parse_flaky_records("") == []
    assert parse_flaky_records(None) == []

def test_parse_flaky_records_fallback():
    res = parse_flaky_records("Just a simple line trace")
    assert len(res) == 1
    assert "Just a simple line trace" in res[0]
