"""gstack_ship_sim.py

A small, offline simulation of the core techniques behind garrytan/gstack:
1. Destructive-command safety guard (blocking high-risk ops like force push,
   unbounded deletion, destructive SQL, or leaked credentials).
2. Multi-role review panel (/review, /qa, /security) catching production bugs
   across distinct review dimensions rather than relying on a single prompt.
3. PR evidence packager (/gstack-ship) producing evidence-backed ship verdicts.
"""

from dataclasses import dataclass, field
import re
from typing import Callable, List, Optional


@dataclass
class GuardResult:
    command: str
    allowed: bool
    risk_level: str  # "SAFE", "SUSPICIOUS", "BLOCKING"
    reason: str


@dataclass
class ReviewFinding:
    role: str
    passed: bool
    blocking_issues: List[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class GStackShipReport:
    diff: str
    allowed_to_ship: bool
    guard_results: List[GuardResult]
    review_findings: List[ReviewFinding]
    test_summary: str
    blocking_reasons: List[str]

    def to_markdown(self) -> str:
        lines = [
            "# gstack Shipping Evidence Report",
            "",
            f"**Verdict:** {'READY TO SHIP' if self.allowed_to_ship else 'SHIP BLOCKED'}",
            "",
            "## 1. Safety Guard Checks",
        ]
        if not self.guard_results:
            lines.append("No shell commands proposed.")
        else:
            for g in self.guard_results:
                status = "PASS" if g.allowed else f"BLOCKED [{g.risk_level}]"
                lines.append(f"- `{g.command}` -> **{status}**: {g.reason}")

        lines.extend(["", "## 2. Review Panel Findings"])
        for rf in self.review_findings:
            verdict = "PASSED" if rf.passed else "FLAGGED"
            lines.append(f"### Role: {rf.role} ({verdict})")
            if rf.notes:
                lines.append(f"Notes: {rf.notes}")
            if rf.blocking_issues:
                lines.append("Blocking issues:")
                for issue in rf.blocking_issues:
                    lines.append(f"  - {issue}")

        lines.extend([
            "",
            "## 3. Test & QA Evidence",
            f"Test Summary: {self.test_summary}",
            "",
            "## 4. Final Decision Rationale",
        ])
        if self.allowed_to_ship:
            lines.append("All safety guardrails, panel reviews, and QA checks passed.")
        else:
            lines.append("Shipping prevented due to the following blocking issues:")
            for b in self.blocking_reasons:
                lines.append(f"- {b}")

        return "\n".join(lines)


class DestructiveCommandGuard:
    """Pre-execution guard catching destructive shell commands."""

    BLOCKED_PATTERNS = [
        (re.compile(r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f*|-f[a-zA-Z]*r[a-zA-Z]*)\s+(/|\*|~|\.\.)", re.IGNORECASE), "Recursive deletion of root, home, or wildcards"),
        (re.compile(r"\bgit\s+push\s+.*(--force|-f)\b", re.IGNORECASE), "Force push to git remote"),
        (re.compile(r"\bgit\s+reset\s+--hard\b", re.IGNORECASE), "Destructive git hard reset"),
        (re.compile(r"\bDROP\s+(DATABASE|TABLE)\b", re.IGNORECASE), "Destructive SQL drop statement"),
        (re.compile(r"\bTRUNCATE\s+TABLE\b", re.IGNORECASE), "Destructive SQL truncate statement"),
        (re.compile(r"\bmkfs\b", re.IGNORECASE), "Filesystem format command"),
        (re.compile(r"(AWS_SECRET_ACCESS_KEY|PRIVATE_KEY|GITHUB_TOKEN)\s*=\s*['\"][^\s'\"]+['\"]"), "Direct credential exposure in command"),
    ]

    def check_command(self, cmd: str) -> GuardResult:
        stripped = cmd.strip()
        for pattern, reason in self.BLOCKED_PATTERNS:
            if pattern.search(stripped):
                return GuardResult(
                    command=cmd,
                    allowed=False,
                    risk_level="BLOCKING",
                    reason=f"Safety guard triggered: {reason}",
                )
        return GuardResult(
            command=cmd,
            allowed=True,
            risk_level="SAFE",
            reason="Command cleared safety guard.",
        )


class ReviewPanel:
    """Multi-perspective review panel simulating gstack's specialized reviewer roles."""

    ROLES = [
        ("LogicReviewer", "Analyze logic errors, off-by-one errors, null dereferences, and state regressions."),
        ("SecurityReviewer", "Analyze injection, insecure deserialization, credentials, and privilege escalation."),
        ("QAVerifier", "Verify behavioral coverage, test assertions, and unhandled edge cases."),
    ]

    def __init__(self, llm_fn: Callable[[str], str]):
        self.llm_fn = llm_fn

    def _parse_llm_response(self, role: str, response: str) -> ReviewFinding:
        lines = [line.strip() for line in response.strip().splitlines() if line.strip()]
        status = True
        issues: List[str] = []
        notes = []

        in_issues = False
        in_notes = False

        for line in lines:
            upper = line.upper()
            if upper.startswith("STATUS:"):
                val = line.split(":", 1)[1].strip().upper()
                if "FAIL" in val or "BLOCK" in val:
                    status = False
                in_issues = False
                in_notes = False
            elif upper.startswith("ISSUES:"):
                in_issues = True
                in_notes = False
            elif upper.startswith("NOTES:"):
                in_issues = False
                in_notes = True
                remainder = line.split(":", 1)[1].strip()
                if remainder:
                    notes.append(remainder)
            elif in_issues:
                clean_issue = line.lstrip("-* \t")
                if clean_issue:
                    issues.append(clean_issue)
            elif in_notes:
                notes.append(line)
            else:
                notes.append(line)

        # If issues were listed, mark passed as False
        if issues:
            status = False

        return ReviewFinding(
            role=role,
            passed=status,
            blocking_issues=issues,
            notes=" ".join(notes).strip(),
        )

    def run_review(self, diff: str, test_summary: str) -> List[ReviewFinding]:
        findings = []
        for role, mandate in self.ROLES:
            prompt = (
                f"You are the {role} in the gstack code review panel.\n"
                f"Mandate: {mandate}\n"
                f"DIFF:\n{diff}\n\n"
                f"TEST SUMMARY:\n{test_summary}\n\n"
                "Respond in this exact format:\n"
                "STATUS: PASS or FAIL\n"
                "ISSUES:\n"
                "- issue 1 (if any)\n"
                "NOTES:\n"
                "summary of your evaluation\n"
            )
            raw_response = self.llm_fn(prompt)
            finding = self._parse_llm_response(role, raw_response)
            findings.append(finding)
        return findings


class GStackShipRunner:
    """Orchestrates safety guard, review panel, and QA evidence packaging."""

    def __init__(self, llm_fn: Optional[Callable[[str], str]] = None):
        self.guard = DestructiveCommandGuard()
        self.llm_fn = llm_fn

    def ship(
        self,
        diff: str,
        test_summary: str,
        proposed_commands: Optional[List[str]] = None,
    ) -> GStackShipReport:
        proposed_commands = proposed_commands or []
        guard_results: List[GuardResult] = []
        blocking_reasons: List[str] = []

        # 1. Destructive-command safety check
        for cmd in proposed_commands:
            gr = self.guard.check_command(cmd)
            guard_results.append(gr)
            if not gr.allowed:
                blocking_reasons.append(f"Guard blocked command: `{cmd}` ({gr.reason})")

        # 2. Panel reviews
        review_findings: List[ReviewFinding] = []
        if self.llm_fn is not None:
            panel = ReviewPanel(self.llm_fn)
            review_findings = panel.run_review(diff, test_summary)
            for rf in review_findings:
                if not rf.passed:
                    for issue in rf.blocking_issues:
                        blocking_reasons.append(f"[{rf.role}] {issue}")

        # 3. Test summary verification
        if not test_summary.strip():
            blocking_reasons.append("No test evidence provided.")
        elif "failed" in test_summary.lower() or "error" in test_summary.lower():
            blocking_reasons.append(f"Test suite has failures: {test_summary}")

        allowed = len(blocking_reasons) == 0

        return GStackShipReport(
            diff=diff,
            allowed_to_ship=allowed,
            guard_results=guard_results,
            review_findings=review_findings,
            test_summary=test_summary,
            blocking_reasons=blocking_reasons,
        )
