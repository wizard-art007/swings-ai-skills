"""Tests for Cypress Simulation Helper and Flaky Test Pattern Detector."""

import sys
from pathlib import Path

# Ensure scripts directory is on sys.path
scripts_dir = str(Path(__file__).parent.parent / "scripts")
if scripts_dir not in sys.path:
    sys.path.insert(0, scripts_dir)

import pytest
from cypress_sim import (
    CypressContext,
    CypressError,
    CypressSpecRunner,
    FlakyTestPatternDetector,
    SpecAttemptResult,
    SpecRunSummary,
)


def test_fluent_assertions_pass():
    context = CypressContext()
    obj = {"id": 101, "role": "admin", "permissions": ["read", "write"]}

    # Chaining assertions
    context.wrap(obj).should("have.property", "role", "admin").should("have.property", "permissions")
    context.wrap(obj["permissions"]).should("contain", "write").should("have.length", 2)
    context.wrap(obj["id"]).should("gt", 100).should("lt", 200)

    snapshots = context.snapshots
    assert len(snapshots) == 6
    assert all(s.passed for s in snapshots)


def test_fluent_assertions_failure():
    context = CypressContext()

    with pytest.raises(CypressError) as exc_info:
        context.wrap("hello").should("eq", "world")
    assert "expected 'hello' to equal 'world'" in str(exc_info.value)

    with pytest.raises(CypressError):
        context.wrap([1, 2]).should("have.length", 5)


def test_fixtures_and_state():
    runner = CypressSpecRunner()
    runner.register_fixture("user_profile", {"username": "cy_tester", "active": True})

    def spec_func(cy: CypressContext):
        cy.fixture("user_profile").should("have.property", "username", "cy_tester")
        cy.get("env").should("eq", "staging")

    summary = runner.run_spec("user_spec", spec_func, state={"env": "staging"})
    assert summary.passed is True
    assert summary.total_attempts == 1


def test_wait_until_polling():
    context = CypressContext()
    counter = {"val": 0}

    def poll_fn():
        counter["val"] += 1
        return counter["val"] if counter["val"] >= 3 else None

    res = context.wait_until(poll_fn, timeout_ms=500, polling_ms=10)
    res.should("eq", 3)


def test_spec_runner_retry_mechanism():
    runner = CypressSpecRunner()
    attempt_counter = {"count": 0}

    def flaky_spec(cy: CypressContext):
        attempt_counter["count"] += 1
        if attempt_counter["count"] < 2:
            raise CypressError("Simulated temporary network glitch")
        cy.wrap(True).should("be.true")

    summary = runner.run_spec("flaky_api_spec", flaky_spec, max_retries=2)
    assert summary.passed is True
    assert summary.total_attempts == 2
    assert summary.attempts[0].passed is False
    assert summary.attempts[1].passed is True


def test_flaky_test_pattern_detector():
    # Case 1: STABLE_PASS
    run_pass1 = SpecRunSummary(
        spec_name="stable_spec",
        passed=True,
        attempts=[SpecAttemptResult(1, True, None, [])],
        total_attempts=1,
    )
    run_pass2 = SpecRunSummary(
        spec_name="stable_spec",
        passed=True,
        attempts=[SpecAttemptResult(1, True, None, [])],
        total_attempts=1,
    )
    analysis = FlakyTestPatternDetector.analyze_spec_history("stable_spec", [run_pass1, run_pass2])
    assert analysis["pattern"] == "STABLE_PASS"
    assert analysis["is_flaky"] is False

    # Case 2: RETRY_RECOVERED
    run_retry = SpecRunSummary(
        spec_name="retry_spec",
        passed=True,
        attempts=[
            SpecAttemptResult(1, False, "Failed step", []),
            SpecAttemptResult(2, True, None, []),
        ],
        total_attempts=2,
    )
    analysis_retry = FlakyTestPatternDetector.analyze_spec_history("retry_spec", [run_retry])
    assert analysis_retry["pattern"] == "RETRY_RECOVERED"
    assert analysis_retry["is_flaky"] is True

    # Case 3: INTERMITTENT
    run_fail = SpecRunSummary(
        spec_name="intermittent_spec",
        passed=False,
        attempts=[SpecAttemptResult(1, False, "Failed", [])],
        total_attempts=1,
    )
    analysis_intermittent = FlakyTestPatternDetector.analyze_spec_history(
        "intermittent_spec", [run_pass1, run_fail]
    )
    assert analysis_intermittent["pattern"] == "INTERMITTENT"
    assert analysis_intermittent["is_flaky"] is True
