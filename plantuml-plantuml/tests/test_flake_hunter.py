"""Tests for the Flake Hunter script."""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../scripts')))

import flake_hunter


def test_detect_flakiness_basic():
    # Matches acceptance check requirements
    results = [True, True, False, True, False]
    assert flake_hunter.detect_flakiness(results) is True


def test_detect_flakiness_stable_pass():
    results = [True, True, True]
    assert flake_hunter.detect_flakiness(results) is False


def test_detect_flakiness_stable_fail():
    results = [False, False, False]
    assert flake_hunter.detect_flakiness(results) is False


def test_detect_flaky_patterns():
    logs = [
        "test_login PASSED",
        "test_login FAILED",
        "test_auth PASSED",
        "test_auth PASSED"
    ]
    patterns = flake_hunter.detect_flaky_patterns(logs)
    assert patterns["test_login"]["flaky"] is True
    assert patterns["test_auth"]["flaky"] is False


def test_generate_flake_sequence():
    analysis = {
        "test_login": {
            "flaky": True,
            "outcomes": ["PASSED", "FAILED"]
        }
    }
    puml = flake_hunter.generate_flake_sequence(analysis)
    assert "@startuml" in puml
    assert "test_login" in puml
    assert "TestRunner" in puml
    assert "@enduml" in puml
