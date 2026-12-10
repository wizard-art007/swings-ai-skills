import sys
import pytest

sys.path.insert(0, "scripts")

from adhd_formatter_sim import ADHDResponseFormatter, ADHDFormatAgent


def fake_llm_verbose(system_prompt: str, user_prompt: str) -> str:
    return (
        "Great question! Let me think about this.\n"
        "Edit src/auth.ts:42 to update the token validation.\n\n"
        "1. Open src/auth.ts\n"
        "2. Replace verifyToken\n"
        "3. Run pytest\n\n"
        "Hope this helps! Let me know if you want to dig deeper."
    )


def test_sanitize_fluff():
    formatter = ADHDResponseFormatter()
    raw_input = (
        "Great question! Let me think about this. Edit src/auth.ts to fix validation. "
        "Hope this helps! Let me know if you want to dig deeper."
    )
    sanitized = formatter.sanitize(raw_input)
    assert "Great question" not in sanitized
    assert "Hope this helps" not in sanitized
    assert "Let me think about this" not in sanitized
    assert "Let me know if you want to dig deeper" not in sanitized
    assert "Edit src/auth.ts to fix validation." in sanitized


def test_format_structured_response():
    formatter = ADHDResponseFormatter()
    action = "Update verifyToken in src/auth.ts"
    steps = ["Open src/auth.ts", "Replace lines 42-58", "Run tests"]
    next_step = "Paste failing test log if any."

    res = formatter.format_structured_response(action, steps, next_step)
    assert "Edit/Action: Update verifyToken in src/auth.ts" in res
    assert "1. Open src/auth.ts" in res
    assert "2. Replace lines 42-58" in res
    assert "3. Run tests" in res
    assert "Next: Paste failing test log if any." in res


def test_adhd_format_agent_run():
    agent = ADHDFormatAgent(llm_fn=fake_llm_verbose)
    result = agent.run_task("Fix the auth validation bug.")

    assert "Great question" not in result
    assert "Hope this helps" not in result
    assert "Edit src/auth.ts:42" in result
    assert "1. Open src/auth.ts" in result


def test_custom_fluff_patterns():
    custom_patterns = [r"(?i)\bfoo bar\b"]
    formatter = ADHDResponseFormatter(fluff_patterns=custom_patterns)
    res = formatter.sanitize("Hello foo bar world!")
    assert res == "Hello world!"


def test_system_prompt_content():
    agent = ADHDFormatAgent(llm_fn=fake_llm_verbose)
    sys_prompt = agent.get_system_prompt()
    assert "Action first" in sys_prompt
    assert "Numbered steps" in sys_prompt
    assert "No fluff" in sys_prompt
