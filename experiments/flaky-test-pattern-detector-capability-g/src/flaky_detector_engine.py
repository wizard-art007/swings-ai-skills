"""Flaky Test Pattern Detector Engine.

Combines log parsing, flake detection, and sequence diagram generation
using vendor skills.
"""

from typing import Any, Dict, List, Optional
from vendor.karatelabs_karate.flaky_detector import detect_patterns
from vendor.plantuml_plantuml.flake_hunter import (
    detect_flaky_patterns,
    generate_flake_sequence,
)


class FlakyDetectorEngine:
    """Engine to process test logs, detect flaky patterns, and generate diagrams."""

    def __init__(self, log_path: Optional[str] = None):
        self.log_path = log_path

    def analyze_logs(self, log_content: str) -> Dict[str, Any]:
        """Analyze log content for flaky test patterns.

        Ensures safe key access to prevent KeyError issues learned from past experience.
        """
        # Use vendor flaky detection
        patterns = detect_flaky_patterns(log_content)
        
        # Normalize structure ensuring all expected keys exist
        if not isinstance(patterns, dict):
            patterns = {"patterns": patterns, "log_count": len(log_content.splitlines())}
        else:
            if "log_count" not in patterns:
                patterns["log_count"] = len(log_content.splitlines())

        return patterns

    def create_sequence_diagram(self, analysis: Dict[str, Any], title: str = "Flaky Test Analysis") -> str:
        """Generate PlantUML sequence diagram from analysis results."""
        return generate_flake_sequence(analysis, title)
