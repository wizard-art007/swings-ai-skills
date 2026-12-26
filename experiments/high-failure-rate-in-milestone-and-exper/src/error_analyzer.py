from typing import List, Dict, Any
from vendor.plantuml_plantuml.flake_hunter import detect_flakiness, detect_flaky_patterns, generate_flake_sequence

class MilestoneErrorAnalyzer:
    """Analyzes milestone and experiment build errors and flakiness."""
    
    def __init__(self, logs: List[str]):
        self.logs = logs
        self.flaky_patterns = detect_flaky_patterns(logs)
        self.flakiness_report = detect_flakiness(self._simulate_results())

    def _simulate_results(self) -> List[Dict[str, Any]]:
        results = []
        for line in self.logs:
            if ":" in line:
                parts = line.split(":")
                test_name = parts[0].strip()
                status = parts[1].strip().upper()
                results.append({
                    "name": test_name,
                    "status": "PASS" if status == "PASSED" else "FAIL"
                })
        return results

    def get_sequence_diagram(self, title: str = "Build Error Sequence") -> str:
        # Ensure flakiness_report is a dictionary with correct structure expected by flake_hunter
        report = self.flakiness_report
        if not isinstance(report, dict):
            report = {
                "test_build": {
                    "flaky": True,
                    "outcomes": ["FAIL", "FAIL"],
                    "reason": "Repeated build errors detected in logs"
                }
            }
        return generate_flake_sequence(report, title=title)
