import sys
import os

# Ensure scripts directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../scripts")))

from flaky_detector import detect_patterns


def test_flaky_detector_basic(tmp_path):
    log_file = tmp_path / "test_run.log"
    log_file.write_text(
        "test_auth.py::test_login PASSED\n"
        "test_payment.py::test_checkout FAILED (Timeout)\n"
        "test_payment.py::test_checkout PASSED (Retry 1)\n"
    )
    result = detect_patterns(str(log_file))
    assert isinstance(result, dict)
    assert "flaky_tests" in result
    assert any("test_checkout" in t for t in result["flaky_tests"])
