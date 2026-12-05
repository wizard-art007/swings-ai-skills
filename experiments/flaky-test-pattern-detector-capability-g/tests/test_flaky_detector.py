"""Tests for Flaky Test Pattern Detector Engine."""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from flaky_detector_engine import FlakyDetectorEngine


def test_analyze_logs_schema():
    """Verify analysis returns correct keys, preventing KeyError issues."""
    engine = FlakyDetectorEngine()
    sample_logs = "[INFO] Test started\n[ERROR] Intermittent timeout in test_auth\n[INFO] Retry passed"
    
    result = engine.analyze_logs(sample_logs)
    
    # Assert expected keys exist based on past failure lessons
    assert isinstance(result, dict), "Result must be a dictionary"
    assert "log_count" in result, "Result must contain 'log_count' key to prevent KeyError"
    assert result["log_count"] == 3


def test_sequence_diagram_generation():
    """Verify PlantUML sequence diagram generation from analysis."""
    engine = FlakyDetectorEngine()
    analysis = {
        "log_count": 10,
        "patterns": ["timeout", "race_condition"],
        "flaky_tests": ["test_auth_flow"]
    }
    
    diagram = engine.create_sequence_diagram(analysis, title="Auth Flake Trace")
    assert isinstance(diagram, str)
    assert len(diagram) > 0
    # PlantUML indicators
    assert "@startuml" in diagram or "Auth Flake Trace" in diagram or "sequence" in diagram.lower()
