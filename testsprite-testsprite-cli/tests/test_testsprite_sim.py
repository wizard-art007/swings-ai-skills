import sys
import os

# Ensure scripts/ is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../scripts')))

from testsprite_sim import TestSpriteSimulatorEngine


def test_generate_test_cases():
    sim = TestSpriteSimulatorEngine()
    spec = {
        "endpoints": [
            {"name": "login", "path": "/login", "expected": ["status == 200", "has_token == true"]}
        ]
    }
    tcs = sim.generate_test_cases(spec)
    assert len(tcs) == 1
    assert tcs[0]["id"] == "tc_1_login"
    assert tcs[0]["target"] == "/login"
    assert "status == 200" in tcs[0]["assertions"]


def test_run_with_retries_success():
    sim = TestSpriteSimulatorEngine({})
    tc = {"id": "tc_1", "target": "/home"}
    result = sim.run_with_retries(tc, max_retries=3)
    assert result["success"] is True
    assert result["attempts"] == 1


def test_run_with_retries_flaky_recovery():
    sim = TestSpriteSimulatorEngine({})
    tc = {"id": "tc_2", "target": "/flaky-page"}
    # Should succeed on third attempt as per simulator logic for /flaky-page
    result = sim.run_with_retries(tc, max_retries=3)
    
    assert result["success"] is True
    assert result["attempts"] == 3


def test_run_with_retries_failure():
    sim = TestSpriteSimulatorEngine({})
    tc = {"id": "tc_3", "target": "/flaky-page"}
    # Max retries set to 2, so it should fail since it recovers on attempt 3
    result = sim.run_with_retries(tc, max_retries=2)
    
    assert result["success"] is False
    assert result["attempts"] == 2
    assert "AssertionError" in result["error"]


def test_simulator_initialization():
    sim = TestSpriteSimulatorEngine({"timeout": 5000})
    assert sim.config["timeout"] == 5000
