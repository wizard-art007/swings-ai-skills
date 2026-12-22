"""
Open Trace Viewer: A small offline Python script to parse and visualize agent trace JSON logs.
Integrates vendor skill: affaan_m_ecc.agent_memory_summarizer (summarize_trace) and
tt_a1i_archify (text_to_mermaid) to generate sequence diagrams from agent execution traces.
"""

import json
import sys
from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace
from vendor.tt_a1i_archify.archify_helper import text_to_mermaid

class TraceViewer:
    def __init__(self, trace_json_str: str):
        try:
            self.data = json.loads(trace_json_str)
        except Exception as e:
            raise ValueError(f"Invalid JSON format: {e}")
        
        if isinstance(self.data, dict):
            self.steps = self.data.get("steps", [])
        elif isinstance(self.data, list):
            self.steps = self.data
        else:
            self.steps = []

    def get_summary(self) -> str:
        """Uses vendor summarizer skill to generate concise step summaries."""
        return summarize_trace(self.steps)

    def generate_sequence_diagram(self) -> str:
        """Transforms trace steps into a text description and generates a Mermaid sequence diagram."""
        lines = []
        for i, step in enumerate(self.steps):
            if isinstance(step, dict):
                actor = step.get("actor", f"Agent_{i}")
                action = step.get("action", step.get("step", "execute"))
                lines.append(f"{actor} does {action}")
            else:
                lines.append(f"System executes step {i}: {str(step)}")
        
        description = "\n".join(lines)
        if not description.strip():
            description = "User initiates task\nAgent processes steps\nAgent completes task"
            
        return text_to_mermaid(description, kind="sequence")

    def export_report(self) -> dict:
        return {
            "total_steps": len(self.steps),
            "summary": self.get_summary(),
            "mermaid_diagram": self.generate_sequence_diagram()
        }
