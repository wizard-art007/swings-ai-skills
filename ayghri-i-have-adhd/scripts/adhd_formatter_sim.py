"""
ADHD-Friendly Response Formatter Simulation (ayghri/i-have-adhd).
Strips filler/fluff from AI outputs and enforces concise, action-first responses.
"""

import re
from typing import Callable, List, Optional

# Fluff / conversational filler regex patterns to strip
DEFAULT_FLUFF_PATTERNS = [
    r"(?i)\bgreat question[.!]*",
    r"(?i)\blet me think about this[.!]*",
    r"(?i)\bhope this helps[.!]*",
    r"(?i)\blet me know if you want to dig deeper[.!]*",
    r"(?i)\bi'd be happy to help[.!]*",
    r"(?i)\bcertainly[.!]*",
    r"(?i)\bsure,?\s+here (is|are)\b",
    r"(?i)\bby the way,?",
]


class ADHDResponseFormatter:
    """Formats LLM text into direct, action-first, ADHD-friendly output."""

    def __init__(self, fluff_patterns: Optional[List[str]] = None):
        self.fluff_patterns = fluff_patterns or DEFAULT_FLUFF_PATTERNS

    def sanitize(self, text: str) -> str:
        """Remove fluff / conversational filler phrases from text."""
        result = text
        for pattern in self.fluff_patterns:
            result = re.sub(pattern, "", result)

        lines = [re.sub(r"[ \t]+", " ", line).strip() for line in result.splitlines()]
        cleaned_lines = []
        for line in lines:
            if line or (cleaned_lines and cleaned_lines[-1]):
                cleaned_lines.append(line)
        return "\n".join(cleaned_lines).strip()

    def format_structured_response(
        self, action: str, steps: List[str], next_step: str
    ) -> str:
        """Construct a standardized ADHD-friendly response."""
        out = [f"Edit/Action: {action.strip()}", ""]
        out.append("Steps:")
        for idx, step in enumerate(steps, 1):
            out.append(f"{idx}. {step.strip()}")
        out.append("")
        out.append(f"Next: {next_step.strip()}")
        return "\n".join(out)


class ADHDFormatAgent:
    """Agent wrapping LLM calls, injecting ADHD rules into system instructions

    and sanitizing outputs.
    """

    def __init__(self, llm_fn: Callable[[str, str], str]):
        self.llm_fn = llm_fn
        self.formatter = ADHDResponseFormatter()

    def get_system_prompt(self) -> str:
        return (
            "System Instruction (ADHD-Friendly Mode):\n"
            "1. Action first: lead with immediate code change or direct answer.\n"
            "2. Numbered steps: list actions in order.\n"
            "3. No fluff: eliminate intros ('Great question!'), sign-offs ('Hope this helps!'), and filler.\n"
            "4. Next step: concise single instruction for what to do next."
        )

    def run_task(self, prompt: str) -> str:
        system = self.get_system_prompt()
        raw_response = self.llm_fn(system, prompt)
        return self.formatter.sanitize(raw_response)
