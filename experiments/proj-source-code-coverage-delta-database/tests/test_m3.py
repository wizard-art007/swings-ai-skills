import sys
sys.path.insert(0, 'src')
from app.analyzer import build_quality_report

def test_build_quality_report():
    old = 'def foo(): pass'
    new = 'def foo(): pass\ndef baz(): pass'
    prompt = 'Table items { id int }'
    report = build_quality_report(new, old, prompt)
    assert 'coverage' in report
    assert 'schema' in report