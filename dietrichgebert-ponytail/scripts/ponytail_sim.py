"""Ponytail Simulator - YAGNI and Safety AI agent helper.

Captures the core principles of DietrichGebert/ponytail:
- Minimalist software engineering (YAGNI): detect bloat, over-engineering, unnecessary libraries.
- High safety standards: flag high-risk operations (SQL injection, path traversal, secret handling, rate limiting).
- Ensure risky logic always comes with test coverage.
"""

import re
from typing import Any, Callable, Dict, List, Optional

# Bloat / over-engineering detection patterns
BLOAT_PATTERNS = [
    (
        r"\b(moment|lodash|jquery|axios)\b",
        "heavy_library_for_simple_task",
        "Use native standard library or built-ins instead of external packages.",
    ),
    (
        r"\b(factory|abstractfactory|builder|singleton|facade|enterprise)\b",
        "over_engineering",
        "Simplify architecture; avoid unnecessary design patterns for small tasks.",
    ),
    (
        r"\b(custom parser|manual string concat|regex parser for html)\b",
        "reinventing_wheel",
        "Use stdlib parsing utilities (e.g., json, html.parser).",
    ),
    (
        r"\b(install|add dependency|third-party|package)\b",
        "unnecessary_dependency",
        "Check if native standard library can fulfill the requirement.",
    ),
]

# Security and operational risk patterns
RISK_PATTERNS = [
    (
        r"\b(sql|query|select|insert|update|delete|where|statement)\b",
        "sql_injection",
        "Database query detected; ensure parameterized queries or ORM and test SQL injection safety.",
    ),
    (
        r"\b(path|filepath|open|read_file|file_path|directory|folder)\b",
        "path_traversal",
        "File path handling detected; ensure path sanitization and test path traversal.",
    ),
    (
        r"\b(token|secret|auth|jwt|password|api_key)\b",
        "forged_tokens",
        "Auth/secret handling detected; ensure validation and secret protection tests.",
    ),
    (
        r"\b(rate|throttle|limit|request_count)\b",
        "rate_limiting",
        "Rate limiting detected; ensure boundary and rate limit tests.",
    ),
]


class PonytailOptimizer:
    """Analyzes plans and draft steps for YAGNI bloat and security risks."""

    def analyze_plan(self, task_description: str, draft_steps: List[str]) -> Dict[str, Any]:
        bloat_detected = []
        risks_identified = set()
        simplified_steps = []

        combined_text_for_risk = (
            task_description.lower() + " " + " ".join(draft_steps).lower()
        )

        # Identify security risks
        for pattern, risk_name, advisory in RISK_PATTERNS:
            if re.search(pattern, combined_text_for_risk, re.IGNORECASE):
                risks_identified.add(risk_name)

        # Detect bloat per step
        for step in draft_steps:
            is_bloat = False
            for pattern, rule_id, recommendation in BLOAT_PATTERNS:
                if re.search(pattern, step, re.IGNORECASE):
                    bloat_detected.append({
                        "step": step,
                        "rule": rule_id,
                        "recommendation": recommendation,
                    })
                    is_bloat = True
                    break

            if not is_bloat:
                simplified_steps.append(step)

        return {
            "original_step_count": len(draft_steps),
            "simplified_step_count": len(simplified_steps),
            "bloat_detected": bloat_detected,
            "risks_identified": sorted(list(risks_identified)),
            "simplified_plan": simplified_steps,
        }


class PonytailAgent:
    """Agent wrapper that enforces Ponytail's YAGNI and safety guidelines."""

    def __init__(self, llm_fn: Optional[Callable[[str, Dict[str, Any]], Dict[str, Any]]] = None):
        self.optimizer = PonytailOptimizer()
        self.llm_fn = llm_fn or self._default_llm

    def _default_llm(self, prompt: str, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "code": "def solution(): pass",
            "tests": "def test_solution(): assert True",
        }

    def run(self, task_description: str, draft_code_or_plan: List[str]) -> Dict[str, Any]:
        analysis = self.optimizer.analyze_plan(task_description, draft_code_or_plan)

        prompt = (
            f"Task: {task_description}\n"
            f"Risks: {', '.join(analysis['risks_identified'])}\n"
            f"Plan: {', '.join(analysis['simplified_plan'])}\n"
            "Keep code minimal (YAGNI). Include unit tests for identified risks."
        )

        llm_response = self.llm_fn(prompt, analysis)

        code = llm_response.get("code", "")
        tests = llm_response.get("tests", "")

        has_tests_for_risk = False
        if analysis["risks_identified"]:
            if tests and ("def test_" in tests or "assert" in tests or "pytest" in tests or "unittest" in tests):
                has_tests_for_risk = True
        else:
            has_tests_for_risk = True

        total_steps = max(1, len(draft_code_or_plan))
        bloat_steps = len(analysis["bloat_detected"])
        yagni_score = round(1.0 - (bloat_steps / total_steps), 2)

        return {
            "task": task_description,
            "analysis": analysis,
            "llm_output": llm_response,
            "has_tests_for_risk": has_tests_for_risk,
            "yagni_score": max(0.0, yagni_score),
        }
