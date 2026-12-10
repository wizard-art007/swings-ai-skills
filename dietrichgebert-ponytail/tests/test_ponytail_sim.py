import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from ponytail_sim import PonytailOptimizer, PonytailAgent


def test_yagni_optimizer_bloat_and_risk():
    optimizer = PonytailOptimizer()
    plan = [
        "Install moment library",
        "Create AbstractFactory builder",
        "Execute SELECT query with %s format",
    ]
    analysis = optimizer.analyze_plan("Fetch user data with SQL query", plan)

    assert analysis["original_step_count"] == 3
    assert len(analysis["bloat_detected"]) == 2
    assert "sql_injection" in analysis["risks_identified"]
    assert analysis["simplified_step_count"] == 1


def test_optimizer_risk_types():
    optimizer = PonytailOptimizer()

    # Path traversal risk
    res1 = optimizer.analyze_plan("Read user file from open path", ["read_file(user_path)"])
    assert "path_traversal" in res1["risks_identified"]

    # Token / auth risk
    res2 = optimizer.analyze_plan("Validate auth token secret", ["verify jwt token"])
    assert "forged_tokens" in res2["risks_identified"]

    # Rate limiting risk
    res3 = optimizer.analyze_plan("Enforce request count limit", ["throttle requests"])
    assert "rate_limiting" in res3["risks_identified"]


def fake_llm_with_tests(prompt, context):
    return {
        "code": "cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))",
        "tests": "def test_sql_injection(): assert safe",
    }


def fake_llm_without_tests(prompt, context):
    return {
        "code": "cursor.execute(f'SELECT * FROM users WHERE id = {user_id}')",
        "tests": "",
    }


def test_ponytail_agent_run_with_tests():
    agent = PonytailAgent(llm_fn=fake_llm_with_tests)
    result = agent.run(
        task_description="Query user data safely from SQL",
        draft_code_or_plan=["Execute SELECT query with format"],
    )

    assert result["has_tests_for_risk"] is True
    assert "sql_injection" in result["analysis"]["risks_identified"]
    assert result["yagni_score"] == 1.0


def test_ponytail_agent_run_without_tests():
    agent = PonytailAgent(llm_fn=fake_llm_without_tests)
    result = agent.run(
        task_description="Fetch user record from SELECT query",
        draft_code_or_plan=["Execute SELECT query"],
    )

    assert result["has_tests_for_risk"] is False


def test_ponytail_agent_no_risks():
    def fake_llm_simple(prompt, context):
        return {
            "code": "return a + b",
            "tests": "def test_add(): assert add(1, 2) == 3",
        }

    agent = PonytailAgent(llm_fn=fake_llm_simple)
    result = agent.run(
        task_description="Add two numbers",
        draft_code_or_plan=["Sum two integers"],
    )

    assert result["has_tests_for_risk"] is True
    assert len(result["analysis"]["risks_identified"]) == 0
    assert result["yagni_score"] == 1.0
