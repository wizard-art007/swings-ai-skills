"""
Prelude 9B Open European Model Analysis tool in pure Python.
Utilizes vendor tools for prompt routing, token estimation, and diagram generation.
"""

import sys
from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
from vendor.juliusbrussee_caveman.llm_token_budget_estimator import estimate_tokens
from vendor.tt_a1i_archify.archify_helper import text_to_mermaid

class PreludeAnalyzer:
    """Offline analyzer for Prelude 9B inference metrics and query routing."""

    def __init__(self, model_name: str = "prelude-9b-eu"):
        self.model_name = model_name

    def route_query(self, prompt: str) -> str:
        """Route prompt and ensure string return type."""
        res = route_prompt(prompt)
        if isinstance(res, dict):
            # Extract agent type or string representation
            return str(res.get("agent_type", res.get("route", "general")))
        return str(res)

    def estimate_cost(self, messages: list) -> int:
        """Estimate token budget for a list of messages."""
        return estimate_tokens(messages, self.model_name)

    def generate_architecture_diagram(self, description: str) -> str:
        """Generate a Mermaid diagram source string from a text description."""
        return text_to_mermaid(description, kind="sequence")

    def analyze_inference(self, prompt: str, messages: list) -> dict:
        """Perform comprehensive offline analysis."""
        route = self.route_query(prompt)
        tokens = self.estimate_cost(messages)
        diagram = self.generate_architecture_diagram(f"User requests {route} with {tokens} tokens")
        return {
            "model": self.model_name,
            "route": route,
            "estimated_tokens": tokens,
            "diagram": diagram
        }
