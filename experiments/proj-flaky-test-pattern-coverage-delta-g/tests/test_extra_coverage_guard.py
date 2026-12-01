import sys
sys.path.insert(0, 'src')
from app.coverage_guard import check_coverage

def test_extra_coverage_guard():
    old_code = 'def foo(): return 1'
    new_code = 'def foo(): return 1\ndef bar(): return 2'
    delta = check_coverage(new_code, old_code)
    assert delta is not None
    assert isinstance(delta, dict)
