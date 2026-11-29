import sys
sys.path.insert(0, 'src')
from app.flaky_coverage_bridge import assess_flaky_coverage_impact

def test_assess_flaky_coverage_impact():
    flaky_report = {
        "flaky_tests": {"test_auth": {"pattern": "retry_pass", "attempts": 2}},
        "total_flaky": 1
    }
    new_code = "def auth():\n    return True\n"
    old_code = "def auth():\n    pass\n"
    result = assess_flaky_coverage_impact(flaky_report, new_code, old_code)
    assert "coverage_delta" in result
    assert result["risk_level"] in ["HIGH", "MEDIUM", "LOW"]
    assert "test_auth" in result["flaky_summary"]