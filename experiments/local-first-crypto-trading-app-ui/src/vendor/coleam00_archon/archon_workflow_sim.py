"""Archon Workflow Simulator: YAML-driven deterministic AI workflow runner.

Captures coleam00/Archon core technique:
- Step-based deterministic workflow defined via configuration (YAML-like dict).
- Agent execution bound to specific steps with strict validation/checks.
- Human-on-the-loop decision queues when confidence/gates are required.
- Full event log and deterministic transcript recording.
"""

import sys
from typing import Dict, Any, List, Callable, Optional


class WorkflowStep:
    def __init__(self, name: str, action: str, requires_approval: bool = False):
        self.name = name
        self.action = action
        self.requires_approval = requires_approval


class WorkflowEngine:
    def __init__(self, workflow_name: str, steps: List[WorkflowStep], llm_fn: Optional[Callable[[str], str]] = None):
        self.workflow_name = workflow_name
        self.steps = steps
        self.llm_fn = llm_fn or (lambda prompt: "Default LLM response for: " + prompt)
        self.event_log: List[Dict[str, Any]] = []
        self.attention_queue: List[Dict[str, Any]] = []

    def log_event(self, step_name: str, event_type: str, details: str) -> None:
        self.event_log.append({
            "step": step_name,
            "type": event_type,
            "details": details
        })

    def run(self, context: Dict[str, Any], approvals: Optional[Dict[str, bool]] = None) -> Dict[str, Any]:
        approvals = approvals or {}
        results: Dict[str, Any] = {"status": "completed", "context": context}

        for step in self.steps:
            self.log_event(step.name, "step_started", f"Starting step {step.name} with action {step.action}")

            if step.requires_approval:
                if step.name not in approvals:
                    # Pause as attention item (Human on the loop)
                    self.attention_queue.append({
                        "step": step.name,
                        "reason": f"Approval required for step: {step.name}",
                        "recommendation": "Review changes and approve to proceed."
                    })
                    self.log_event(step.name, "paused", "Paused for human decision")
                    results["status"] = "paused"
                    results["paused_at"] = step.name
                    return results
                elif not approvals[step.name]:
                    self.log_event(step.name, "rejected", "Step rejected by human gate")
                    results["status"] = "rejected"
                    results["rejected_at"] = step.name
                    return results
                else:
                    self.log_event(step.name, "approved", "Human approval granted")

            # Execute action via simulated agent/LLM
            prompt = f"Execute action '{step.action}' for workflow '{self.workflow_name}' with context {context}"
            response = self.llm_fn(prompt)
            context[f"{step.name}_output"] = response
            self.log_event(step.name, "step_completed", f"Completed with output: {response}")

        results["status"] = "success"
        return results


def create_sdlc_workflow(llm_fn: Optional[Callable[[str], str]] = None) -> WorkflowEngine:
    steps = [
        WorkflowStep("plan", "Generate implementation plan", requires_approval=False),
        WorkflowStep("implement", "Write code and tests", requires_approval=False),
        WorkflowStep("review", "Review code quality and coverage", requires_approval=True),
        WorkflowStep("merge", "Merge pull request", requires_approval=False),
    ]
    return WorkflowEngine("SDLC Factory", steps, llm_fn)
