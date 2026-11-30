import sys
sys.path.insert(0, 'src')
from app.flaky_analyzer import analyze_flakiness


def test_extra_flaky_analyzer_sleep():
    code = "import time\ndef test_foo():\n    time.sleep(0.5)\n"
    res = analyze_flakiness(code)
    assert res['is_flaky'] is True
    assert any('sleep' in p.lower() for p in res['patterns'])


def test_extra_flaky_analyzer_network_and_random():
    code = """
import requests
import random

def test_api():
    val = random.randint(1, 10)
    resp = requests.get("https://example.com")
"""
    res = analyze_flakiness(code)
    assert res['is_flaky'] is True
    assert any('network' in p.lower() for p in res['patterns'])
    assert any('random' in p.lower() for p in res['patterns'])


def test_extra_flaky_analyzer_invalid_syntax():
    code = "def test_invalid(: time.sleep(1)"
    res = analyze_flakiness(code)
    assert res['is_flaky'] is True
    assert any('sleep' in p.lower() for p in res['patterns'])
