"""
Experiment Debugger module to analyze experiment failure conditions,
validate input data types prior to iteration, and leverage vendor graph helpers
to generate failure analysis workflows and Mermaid diagrams.
"""

import sys
from typing import Dict, Any, List, Optional

from vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper import (
    parse_text_description,
    build_pattern_spec,
    to_mermaid,
)

class ExperimentDebugger:
    """Analyzes experiment runs, detects failure modes, validates types, and generates diagrams."""

    def __init__(self, threshold: float = 0.5):
        self.threshold = threshold

    def validate_experiment_record(self, record: Any) -> Dict[str, Any]:
        """Validate data types before iteration to prevent AttributeError on booleans/non-dicts."""
        if not isinstance(record, dict):
            raise AttributeError(f"Expected dict experiment record, got {type(record).__name__}: {record!r}")
        
        if "items" not in record:
            raise KeyError("Experiment record missing required 'items' field.")

        items = record["items"]
        if not isinstance(items, list):
            raise AttributeError(f"Expected 'items' to be a list, got {type(items).__name__}")

        return record

    def analyze_failure_conditions(self, experiment_data: List[Any]) -> Dict[str, Any]:
        """Analyze a list of experiment records, safely validating types and counting failures."""
        total_runs = len(experiment_data)
        failures = 0
        failure_reasons: Dict[str, int] = {}
        validated_runs = 0

        for raw_record in experiment_data:
            try:
                record = self.validate_experiment_record(raw_record)
                validated_runs += 1
                status = record.get("status", "success")
                if status != "success":
                    failures += 1
                    reason = record.get("reason", "unknown_error")
                    failure_reasons[reason] = failure_reasons.get(reason, 0) + 1
            except (AttributeError, KeyError, TypeError) as e:
                failures += 1
                reason = f"malformed_record_{type(e).__name__}"
                failure_reasons[reason] = failure_reasons.get(reason, 0) + 1

        failure_rate = (failures / total_runs) if total_runs > 0 else 0.0
        high_failure = failure_rate > self.threshold

        return {
            "total_runs": total_runs,
            "validated_runs": validated_runs,
            "failures": failures,
            "failure_rate": failure_rate,
            "high_failure": high_failure,
            "failure_reasons": failure_reasons
        }

    def generate_failure_workflow_mermaid(self, analysis_result: Dict[str, Any]) -> str:
        """Use vendor graph_helper to build a Mermaid diagram representing experiment diagnostics."""
        failure_rate_pct = int(analysis_result.get("failure_rate", 0.0) * 100)
        is_high = analysis_result.get("high_failure", False)
        
        description = (
            f"Start -> ValidateInput; "
            f"ValidateInput -> TypeCheckFailed [condition: invalid type]; "
            f"ValidateInput -> RunExperiment [condition: valid]; "
            f"RunExperiment -> ExperimentFailed [condition: rate {failure_rate_pct}%]; "
            f"RunExperiment -> ExperimentSuccess [condition: passed]; "
            f"ExperimentFailed -> TriggerDebugger [condition: high_failure={is_high}]"
        )
        
        graph_spec = parse_text_description(description)
        mermaid_markup = to_mermaid(graph_spec, style="default", direction="TD")
        return mermaid_markup
