import sys
sys.path.insert(0, 'src')
from app.coverage_delta import calculate_test_coverage_delta


def test_coverage_delta_identical():
    code = "def test():\n    assert True"
    delta = calculate_test_coverage_delta(code, code)
    assert isinstance(delta, dict)
    assert 'added_lines' in delta
    assert 'removed_lines' in delta


def test_coverage_delta_diff():
    old_code = "def test():\n    pass"
    new_code = "def test():\n    import time\n    time.sleep(1)"
    delta = calculate_test_coverage_delta(old_code, new_code)
    assert isinstance(delta, dict)
    assert 'added_lines' in delta
    assert 'removed_lines' in delta
    assert len(delta['added_lines']) > 0
