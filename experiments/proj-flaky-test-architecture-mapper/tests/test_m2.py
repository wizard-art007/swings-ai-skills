import sys
sys.path.insert(0, 'src')
from app.coverage_delta import calculate_test_coverage_delta
from vendor.sebastianbergmann_php_code_coverage.test_coverage_analyzer import calculate_delta

def test_calculate_test_coverage_delta():
    old_code = "def test():\n    x = 1\n    assert x == 1"
    new_code = "def test():\n    x = 1\n    if x:\n        assert x == 1"
    
    # Mock the vendor function behavior for testing if needed, but we call the project wrapper
    # The project function should wrap the vendor logic
    delta = calculate_test_coverage_delta(old_code, new_code)
    assert isinstance(delta, dict)
    assert 'added_lines' in delta
    assert 'removed_lines' in delta
    # The new code has an extra line 'if x:' and indented assert
    assert len(delta['added_lines']) > 0