import sys
sys.path.insert(0, 'src')
from app.flaky_coverage_bridge import assess_flaky_coverage_impact

def test_extra_flaky_coverage_impact_empty():
    res = assess_flaky_coverage_impact({}, "", "")
    assert "coverage_delta" in res
    assert res["risk_level"] in ["HIGH", "MEDIUM", "LOW"]
    assert res["flaky_summary"] == {}

def test_extra_flaky_coverage_impact_multiple():
    flaky_report = {
        "flaky_tests": {
            "t1": {"pattern": "retry_pass", "attempts": 3},
            "t2": {"pattern": "inconsistent_commit", "attempts": 2},
            "t3": {"pattern": "retry_pass", "attempts": 2}
        },
        "total_flaky": 3
    }
    new_code = "def f(): return 1\ndef g(): return 2\n"
    old_code = "def f(): pass\n"
    res = assess_flaky_coverage_impact(flaky_report, new_code, old_code)
    assert res["risk_level"] == "HIGH"
    assert len(res["flaky_summary"]) == 3
