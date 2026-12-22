import sys
from pathlib import Path

# Insert scripts/ directory into sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from gstack_ship_sim import (
    DestructiveCommandGuard,
    GStackShipRunner,
    ReviewPanel,
)


def test_destructive_command_guard_catches_danger():
    guard = DestructiveCommandGuard()

    # Blocked commands
    dangerous_cmds = [
        "rm -rf /",
        "rm -rf *",
        "git push origin main --force",
        "git reset --hard HEAD~1",
        "DROP TABLE users;",
        "TRUNCATE TABLE audit_logs;",
        "export GITHUB_TOKEN='ghp_secrettoken12345'",
    ]
    for cmd in dangerous_cmds:
        res = guard.check_command(cmd)
        assert not res.allowed, f"Expected {cmd} to be blocked"
        assert res.risk_level == "BLOCKING"
        assert "Safety guard triggered" in res.reason

    # Allowed safe commands
    safe_cmds = [
        "git status",
        "pytest -v",
        "npm test",
        "python -m build",
        "git commit -m 'feat: add validator'",
    ]
    for cmd in safe_cmds:
        res = guard.check_command(cmd)
        assert res.allowed, f"Expected {cmd} to be allowed"
        assert res.risk_level == "SAFE"


def test_review_panel_with_mock_llm():
    def mock_panel_llm(prompt: str) -> str:
        if "LogicReviewer" in prompt:
            return (
                "STATUS: FAIL\n"
                "ISSUES:\n"
                "- Potential NoneType dereference if user record is missing\n"
                "NOTES:\n"
                "Missing null check on profile query."
            )
        elif "SecurityReviewer" in prompt:
            return (
                "STATUS: PASS\n"
                "NOTES:\n"
                "No raw SQL or unescaped user inputs detected."
            )
        else:  # QAVerifier
            return (
                "STATUS: PASS\n"
                "NOTES:\n"
                "Unit tests cover positive cases."
            )

    panel = ReviewPanel(mock_panel_llm)
    findings = panel.run_review(
        diff="+ def get_user_name(u): return u.name",
        test_summary="5 passed in 0.2s",
    )

    assert len(findings) == 3
    logic_finding = next(f for f in findings if f.role == "LogicReviewer")
    assert not logic_finding.passed
    assert "Potential NoneType dereference" in logic_finding.blocking_issues[0]

    sec_finding = next(f for f in findings if f.role == "SecurityReviewer")
    assert sec_finding.passed
    assert len(sec_finding.blocking_issues) == 0


def test_ship_runner_happy_path():
    def all_pass_llm(prompt: str) -> str:
        return "STATUS: PASS\nNOTES:\nLooks clean and well-tested."

    runner = GStackShipRunner(llm_fn=all_pass_llm)
    report = runner.ship(
        diff="+ def add(a, b): return a + b",
        test_summary="10 passed in 0.12s",
        proposed_commands=["pytest", "git add .", "git commit -m 'feat: add helper'"],
    )

    assert report.allowed_to_ship is True
    assert len(report.blocking_reasons) == 0
    markdown = report.to_markdown()
    assert "READY TO SHIP" in markdown
    assert "All safety guardrails, panel reviews, and QA checks passed." in markdown


def test_ship_runner_blocks_on_dangerous_command_and_failed_test():
    def all_pass_llm(prompt: str) -> str:
        return "STATUS: PASS\nNOTES:\nCode looks fine."

    runner = GStackShipRunner(llm_fn=all_pass_llm)
    report = runner.ship(
        diff="+ # minor comment",
        test_summary="2 failed, 8 passed in 0.4s",
        proposed_commands=["git push --force origin main"],
    )

    assert report.allowed_to_ship is False
    assert any("Guard blocked command" in r for r in report.blocking_reasons)
    assert any("Test suite has failures" in r for r in report.blocking_reasons)
    markdown = report.to_markdown()
    assert "SHIP BLOCKED" in markdown
    assert "BLOCKED [BLOCKING]" in markdown
