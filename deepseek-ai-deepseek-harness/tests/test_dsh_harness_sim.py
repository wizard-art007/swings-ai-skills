import sys
from pathlib import Path

# Insert scripts folder to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import pytest
from dsh_harness_sim import DSHHarness, BasePlugin, LoggingPlugin, ToolGuardPlugin, StepResult


def test_harness_initialization_and_tool_registration():
    harness = DSHHarness()
    harness.register_tool("add", "Add two numbers", lambda a, b: a + b)

    assert "add" in harness.tools
    assert harness.call_tool("add", a=2, b=3) == 5
    assert "tool_registered:add" in harness.events


def test_plugin_loading_and_logging_plugin():
    harness = DSHHarness()
    logger = LoggingPlugin()
    harness.use(logger)

    assert "logger" in harness.plugins
    assert "plugin_loaded:logger" in harness.events
    assert "Logger initialized" in logger.logs


def test_tool_guard_plugin_interception():
    harness = DSHHarness()
    harness.register_tool("danger_tool", "Dangerous action", lambda: "executed")
    
    guard = ToolGuardPlugin(blocked_tools=["danger_tool"])
    harness.use(guard)

    res = harness.call_tool("danger_tool")
    assert res == {"status": "error", "message": "Tool 'danger_tool' blocked by policy"}


def test_agent_run_loop_single_step():
    harness = DSHHarness()
    
    def fake_llm(messages, available_tools):
        return {
            "thought": "Direct answer ready.",
            "final_answer": "42"
        }

    result = harness.run("What is the answer?", fake_llm)
    assert result.step_num == 1
    assert result.final_output == "42"
    assert len(harness.context["history"]) == 2


def test_agent_run_loop_with_tool_call():
    harness = DSHHarness()
    harness.register_tool("square", "Square a number", lambda x: x * x)
    logger = LoggingPlugin()
    harness.use(logger)

    responses = [
        {
            "thought": "Let me compute square of 5.",
            "tool_call": {"name": "square", "args": {"x": 5}}
        },
        {
            "thought": "I have the calculation.",
            "final_answer": "25"
        }
    ]

    def fake_llm(messages, available_tools):
        return responses.pop(0)

    result = harness.run("Calculate square of 5", fake_llm, max_steps=3)
    assert result.final_output == "25"
    assert "Starting step 1" in logger.logs
    assert "Completed step 2" in logger.logs


def test_unregistered_tool_raises_key_error():
    harness = DSHHarness()
    with pytest.raises(KeyError):
        harness.call_tool("unknown_tool")
