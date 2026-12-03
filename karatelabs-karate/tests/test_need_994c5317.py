from captools import load_tool

def test_flaky_test_detector(tmp_path):
    m = load_tool('*', 'flaky_detector')
    
    # Create sample test log with intermittent failures and retry antipatterns
    log_file = tmp_path / "test_run.log"
    log_file.write_text(
        "test_auth.py::test_login PASSED\n"
        "test_payment.py::test_checkout FAILED (Timeout)\n"
        "test_payment.py::test_checkout PASSED (Retry 1)\n"
        "test_payment.py::test_checkout PASSED (Retry 2)\n"
    )
    
    result = m.detect_patterns(str(log_file))
    assert isinstance(result, dict)
    assert "flaky_tests" in result
    assert any("test_checkout" in t for t in result["flaky_tests"])
