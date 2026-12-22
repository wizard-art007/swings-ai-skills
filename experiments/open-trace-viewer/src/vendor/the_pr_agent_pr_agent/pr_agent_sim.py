"""
PR Agent Simulator - Offline Python helper simulating PR-Agent core techniques:
1. Diff parsing (git diff format into structured hunks and changes)
2. Prompt construction for PR review, PR description, and code improvement
3. LLM interaction abstraction (fakeable for testing)
4. Structured review parsing and report generation
"""

from dataclasses import dataclass, field
import json
import re
from typing import Callable, List, Optional, Dict, Any


@dataclass
class FileDiff:
    filename: str
    status: str  # 'modified', 'added', 'deleted'
    added_lines: List[str] = field(default_factory=list)
    removed_lines: List[str] = field(default_factory=list)
    hunks: List[str] = field(default_factory=list)


def parse_git_diff(diff_text: str) -> List[FileDiff]:
    """Parse a unified git diff text into structured FileDiff objects."""
    file_diffs: List[FileDiff] = []
    current_file: Optional[FileDiff] = None

    lines = diff_text.splitlines()
    for line in lines:
        if line.startswith("diff --git"):
            match = re.search(r"a/(.+) b/(.+)", line)
            if match:
                filename = match.group(2)
            else:
                filename = "unknown"
            current_file = FileDiff(filename=filename, status="modified")
            file_diffs.append(current_file)
        elif current_file is not None:
            if line.startswith("new file mode"):
                current_file.status = "added"
            elif line.startswith("deleted file mode"):
                current_file.status = "deleted"
            elif line.startswith("@@"):
                current_file.hunks.append(line)
            elif line.startswith("+") and not line.startswith("+++"):
                current_file.added_lines.append(line[1:])
            elif line.startswith("-") and not line.startswith("---"):
                current_file.removed_lines.append(line[1:])

    return file_diffs


@dataclass
class ReviewResult:
    summary: str
    score: int
    key_changes: List[str]
    code_suggestions: List[Dict[str, str]]
    labels: List[str]


class PRAgent:
    """Simulated PR Agent tool runner."""

    def __init__(self, llm_fn: Callable[[str], str]):
        self.llm_fn = llm_fn

    def review_pr(self, pr_title: str, pr_description: str, diff_text: str) -> ReviewResult:
        """Run /review command on diff."""
        parsed_diffs = parse_git_diff(diff_text)
        diff_summary = f"Files changed: {len(parsed_diffs)}\n"
        for fd in parsed_diffs:
            diff_summary += f"File: {fd.filename} ({fd.status}), +{len(fd.added_lines)} -{len(fd.removed_lines)}\n"

        prompt = (
            f"Command: /review\n"
            f"PR Title: {pr_title}\n"
            f"PR Description: {pr_description}\n"
            f"Diff Summary:\n{diff_summary}\n"
            f"Full Diff:\n{diff_text}\n\n"
            "Respond in JSON with keys: summary, score, key_changes, code_suggestions, labels"
        )

        response_str = self.llm_fn(prompt)
        try:
            data = json.loads(response_str)
        except json.JSONDecodeError:
            data = {
                "summary": response_str,
                "score": 7,
                "key_changes": [],
                "code_suggestions": [],
                "labels": ["needs-review"],
            }

        return ReviewResult(
            summary=data.get("summary", ""),
            score=int(data.get("score", 5)),
            key_changes=data.get("key_changes", []),
            code_suggestions=data.get("code_suggestions", []),
            labels=data.get("labels", []),
        )

    def describe_pr(self, diff_text: str) -> Dict[str, Any]:
        """Run /describe command to auto-generate PR title and summary."""
        parsed_diffs = parse_git_diff(diff_text)
        prompt = (
            f"Command: /describe\n"
            f"Diff:\n{diff_text}\n\n"
            "Respond in JSON with keys: title, description, type"
        )
        response_str = self.llm_fn(prompt)
        try:
            return json.loads(response_str)
        except json.JSONDecodeError:
            return {
                "title": "Update code",
                "description": f"Modified {len(parsed_diffs)} files.",
                "type": "refactor",
            }

    def generate_inline_comments(self, diff_text: str) -> List[Dict[str, str]]:
        """Generate targeted inline code review comments."""
        prompt = (
            f"Command: /improve\n"
            f"Diff:\n{diff_text}\n\n"
            "Respond in JSON array of objects with keys: file, line, comment, suggestion"
        )
        response_str = self.llm_fn(prompt)
        try:
            return json.loads(response_str)
        except json.JSONDecodeError:
            return []
