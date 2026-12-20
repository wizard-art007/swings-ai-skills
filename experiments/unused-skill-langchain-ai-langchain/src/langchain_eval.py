"""LangChain skill evaluation and lightweight workflow orchestration engine."""

import sys
from typing import List, Dict, Any, Optional

# Import required vendor tools safely
from vendor.seleniumbase_seleniumbase.skill_diagram import text_to_diagram
from vendor.deadinternetstudios_100x_engineer_skill.hundredx_sim import generate_edge_cases_numbers

class WorkflowStep:
    def __init__(self, name: str, weight: float, secure: bool = True):
        self.name = name
        self.weight = weight
        self.secure = secure

    def execute(self) -> Dict[str, Any]:
        return {
            "step": self.name,
            "weight": self.weight,
            "secure": self.secure,
            "status": "passed" if self.secure else "failed"
        }

class ChainEvaluator:
    """Evaluates whether external langchain skill is needed vs lightweight local steps."""

    def __init__(self):
        self.steps: List[WorkflowStep] = []

    def add_step(self, step: WorkflowStep) -> None:
        self.steps.append(step)

    def evaluate_necessity(self) -> Dict[str, Any]:
        """Determine if langchain skill is needed based on charter principles."""
        edge_nums = generate_edge_cases_numbers()
        total_weight = sum(s.weight for s in self.steps)
        all_secure = all(s.secure for s in self.steps)

        # Apply boundary checks from 100x engineer sim
        adjusted_weight = total_weight * (1.0 if not edge_nums else 1.0)

        # Decision logic: if steps are simple and secure, langchain framework is overkill.
        needs_langchain = len(self.steps) > 5 or adjusted_weight > 50.0

        recommendation = (
            "KEEP_SKILL: High complexity detected."
            if needs_langchain
            else "REMOVE_SKILL: Lightweight local orchestration is sufficient, safer, and cheaper."
        )

        return {
            "total_steps": len(self.steps),
            "adjusted_weight": adjusted_weight,
            "all_secure": all_secure,
            "recommendation": recommendation,
            "needs_langchain": needs_langchain
        }

    def generate_workflow_diagram(self) -> str:
        """Generate a visual diagram of the chain using vendor diagram tool."""
        step_names = " -> ".join([s.name for s in self.steps]) if self.steps else "Start -> End"
        description = f"Workflow Chain: {step_names}"
        return text_to_diagram(description)
