import sys
sys.path.insert(0, 'src')
from app.flaky_detector import analyze_flaky_tests

def test_analyze_flaky_tests():
    history = [
        {"test_id": "test_auth", "status": "pass"},
        {"test_id": "test_auth", "status": "fail"},
        {"test_id": "test_auth", "status": "pass"},
        {"test_id": "test_payment", "status": "pass"},
        {"test_id": "test_payment", "status": "pass"}
    ]
    feature_dsl = """
    Feature: Authentication API
    Scenario: Verify Token
        Given path '/auth'
        When method get
        Then status 200
    """
    report = analyze_flaky_tests(history, feature_dsl)
    assert report["flaky_count"] == 1
    assert "test_auth" in report["flaky_tests"]
    assert report["flaky_tests"]["test_auth"]["flake_rate"] == 1 / 3
    assert len(report["scenarios"]) == 1
    assert report["scenarios"][0]["name"] == "Verify Token"
