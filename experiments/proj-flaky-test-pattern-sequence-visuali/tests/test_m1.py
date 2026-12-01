import sys
sys.path.insert(0, 'src')
from app.flaky_visualizer import parse_flaky_records

def test_parse_flaky_records():
    text = 'Feature: flaky test\nScenario: login flake\n* match actual == expected'
    res = parse_flaky_records(text)
    assert len(res) >= 1
    assert 'login flake' in res[0]