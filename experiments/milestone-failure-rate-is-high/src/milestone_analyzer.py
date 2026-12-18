import sys
import os

# Ensure vendor modules are reachable if needed
VENDOR_DIR = os.path.join(os.path.dirname(__file__), "vendor")
if VENDOR_DIR not in sys.path:
    sys.path.insert(0, VENDOR_DIR)

from vendor.plantuml_plantuml.flake_hunter import (
    detect_flakiness,
    detect_flaky_patterns,
    generate_flake_sequence,
)
from vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper import (
    parse_text_description,
    build_pattern_spec,
    to_mermaid,
)

class MilestoneAnalyzer:
    """
    Analyzes milestone execution logs and test results to diagnose failure rates,
    detect flaky steps, and generate diagnostic flowchart and sequence diagrams.
    """

    def __init__(self, milestone_name: str):
        self.milestone_name = milestone_name
        self.execution_logs = []
        self.test_results = []

    def add_log(self, log_line: str):
        self.execution_logs.append(log_line)

    def add_test_result(self, test_name: str, passed: bool):
        self.test_results.append({"test": test_name, "passed": passed})

    def analyze_stability(self) -> dict:
        """
        Detects flakiness and flaky patterns in the gathered logs and test results.
        """
        flake_detection = detect_flakiness(self.test_results)
        patterns = detect_flaky_patterns("\n".join(self.execution_logs))
        
        failed_count = sum(1 for r in self.test_results if not r["passed"])
        total_count = len(self.test_results)
        failure_rate = (failed_count / total_count) if total_count > 0 else 0.0

        return {
            "milestone": self.milestone_name,
            "failure_rate": failure_rate,
            "flakiness": flake_detection,
            "patterns": patterns,
        }

    def generate_diagnostic_diagram(self) -> str:
        """
        Generates a Mermaid diagram representing the milestone workflow and failure points
        using the tech graph diagram helper.
        """
        description = f"Milestone:{self.milestone_name} -> RunTests -> CheckFlake -> ReportDiagnostics"
        graph_spec = parse_text_description(description)
        mermaid_markup = to_mermaid(graph_spec, style="default", direction="TD")
        return mermaid_markup

    def generate_flake_sequence_diagram(self) -> str:
        """
        Generates a PlantUML sequence diagram for flaky tests using flake_hunter.
        """
        analysis = self.analyze_stability()
        return generate_flake_sequence(analysis, title=f"Flake Analysis: {self.milestone_name}")
