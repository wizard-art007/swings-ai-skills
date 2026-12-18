import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from milestone_analyzer import MilestoneAnalyzer

def test_milestone_analyzer_basic():
    analyzer = MilestoneAnalyzer("Milestone-1-Experiment")
    analyzer.add_log("INFO: Starting pre-flight sandbox checks.")
    analyzer.add_log("WARNING: Intermittent timeout during sandbox verification.")
    analyzer.add_test_result("test_sandbox_preflight", True)
    analyzer.add_test_result("test_sandbox_preflight", False)
    analyzer.add_test_result("test_sandbox_preflight", True)

    analysis = analyzer.analyze_stability()
    assert analysis["milestone"] == "Milestone-1-Experiment"
    assert "failure_rate" in analysis
    assert analysis["failure_rate"] > 0.0

def test_diagnostic_diagram_generation():
    analyzer = MilestoneAnalyzer("Milestone-2-Diagnostics")
    diagram = analyzer.generate_diagnostic_diagram()
    assert isinstance(diagram, str)
    assert len(diagram) > 0
    # Mermaid flowchart or graph syntax check
    assert "graph" in diagram or "subgraph" in diagram or "Milestone" in diagram

def test_flake_sequence_generation():
    analyzer = MilestoneAnalyzer("Milestone-3-Stability")
    analyzer.add_test_result("test_flaky_module", False)
    analyzer.add_test_result("test_flaky_module", True)
    seq_diag = analyzer.generate_flake_sequence_diagram()
    assert isinstance(seq_diag, str)
    assert "@startuml" in seq_diag
    assert "@enduml" in seq_diag
