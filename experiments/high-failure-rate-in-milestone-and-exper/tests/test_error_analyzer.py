import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from error_analyzer import MilestoneErrorAnalyzer

def test_error_analyzer_init():
    logs = [
        "test_milestone_compile: PASSED",
        "test_experiment_run: FAILED"
    ]
    analyzer = MilestoneErrorAnalyzer(logs)
    assert analyzer.flaky_patterns is not None

def test_simulation_results():
    logs = [
        "test_alpha: PASSED",
        "test_beta: FAILED"
    ]
    analyzer = MilestoneErrorAnalyzer(logs)
    results = analyzer._simulate_results()
    assert len(results) == 2
    assert results[0]["status"] == "PASS"
    assert results[1]["status"] == "FAIL"

def test_sequence_generation():
    logs = [
        "test_build: FAILED",
        "test_build: FAILED",
    ]
    analyzer = MilestoneErrorAnalyzer(logs)
    diagram = analyzer.get_sequence_diagram("Build Error Analysis")
    assert isinstance(diagram, str)
    assert "PlantUML" in diagram or "@startuml" in diagram
