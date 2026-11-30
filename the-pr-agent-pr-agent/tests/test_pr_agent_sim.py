import sys
import json
import pytest

sys.path.insert(0, 'scripts')

from pr_agent_sim import parse_git_diff, PRAgent, ReviewResult, FileDiff


SAMPLE_DIFF = """diff --git a/auth.py b/auth.py
new file mode 100644
index 0000000..e69de29
--- /dev/null
+ b/auth.py
@@ -0,0 +1,5 @@
+def login(username, password):
+    if username == "admin" and password == "secret":
+        return True
+    return False
diff --git a/utils.py b/utils.py
--- a/utils.py
+++ b/utils.py
@@ -10,2 +10,2 @@
-def old_func():
-    pass
+def new_func():
+    return True
"""


def fake_llm_review(prompt: str) -> str:
    if "Command: /review" in prompt:
        return json.dumps({
            "summary": "Adds authentication module and updates utility functions.",
            "score": 8,
            "key_changes": ["Added auth.py with login function", "Updated utils.py"],
            "code_suggestions": [
                {"file": "auth.py", "comment": "Hardcoded credentials detected."}
            ],
            "labels": ["security", "feature"]
        })
    elif "Command: /describe" in prompt:
        return json.dumps({
            "title": "feat: Add basic authentication and update helper utils",
            "description": "Introduces simple login authentication logic in auth.py.",
            "type": "feature"
        })
    elif "Command: /improve" in prompt:
        return json.dumps([
            {
                "file": "auth.py",
                "line": "2",
                "comment": "Avoid hardcoding secret passwords directly in Python code.",
                "suggestion": "Use environment variables or hash comparison."
            }
        ])
    return json.dumps({"status": "unknown command"})


def test_parse_git_diff():
    diffs = parse_git_diff(SAMPLE_DIFF)
    assert len(diffs) == 2

    auth_diff = diffs[0]
    assert auth_diff.filename == "auth.py"
    assert auth_diff.status == "added"
    assert len(auth_diff.added_lines) == 5

    utils_diff = diffs[1]
    assert utils_diff.filename == "utils.py"
    assert utils_diff.status == "modified"
    assert len(utils_diff.removed_lines) == 2
    assert len(utils_diff.added_lines) == 2


def test_pr_agent_review():
    agent = PRAgent(fake_llm_review)
    result = agent.review_pr("Add Auth", "Initial auth implementation", SAMPLE_DIFF)

    assert isinstance(result, ReviewResult)
    assert result.score == 8
    assert "authentication module" in result.summary
    assert len(result.key_changes) == 2
    assert "security" in result.labels
    assert len(result.code_suggestions) == 1


def test_pr_agent_describe():
    agent = PRAgent(fake_llm_review)
    desc = agent.describe_pr(SAMPLE_DIFF)

    assert desc["title"].startswith("feat:")
    assert desc["type"] == "feature"
    assert "auth.py" in desc["description"]


def test_pr_agent_improve():
    agent = PRAgent(fake_llm_review)
    suggestions = agent.generate_inline_comments(SAMPLE_DIFF)

    assert len(suggestions) == 1
    assert suggestions[0]["file"] == "auth.py"
    assert "hardcoding" in suggestions[0]["comment"]


def test_pr_agent_fallback_on_invalid_json():
    def invalid_llm(prompt: str) -> str:
        return "Plain text raw LLM output without JSON formatting"

    agent = PRAgent(invalid_llm)
    review = agent.review_pr("Test PR", "Desc", SAMPLE_DIFF)
    assert review.summary == "Plain text raw LLM output without JSON formatting"
    assert review.score == 7

    desc = agent.describe_pr(SAMPLE_DIFF)
    assert desc["title"] == "Update code"

    comments = agent.generate_inline_comments(SAMPLE_DIFF)
    assert comments == []
