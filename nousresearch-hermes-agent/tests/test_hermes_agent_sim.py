import sys
sys.path.insert(0, 'scripts')

import pytest
from hermes_agent_sim import HermesAgent, MemoryStore, Skill


def test_hermes_agent_basic_chat():
    def mock_llm(messages, skills, tools):
        return {"response": "Hello! How can I help you?", "tool_call": None}

    agent = HermesAgent(mock_llm)
    res = agent.run("Hi there")
    assert res["response"] == "Hello! How can I help you?"
    assert res["turns"] == 1
    assert len(agent.memory.session_history) == 2


def test_hermes_agent_tool_calling_and_memory():
    step = 0

    def mock_llm(messages, skills, tools):
        nonlocal step
        step += 1
        if step == 1:
            return {
                "response": "Saving user name...",
                "tool_call": {
                    "name": "save_user_fact",
                    "args": {"key": "name", "value": "Alice"}
                }
            }
        else:
            return {
                "response": "Saved your name Alice!",
                "tool_call": None
            }

    agent = HermesAgent(mock_llm)
    res = agent.run("My name is Alice")
    assert res["response"] == "Saved your name Alice!"
    assert res["user_profile"] == {"name": "Alice"}
    assert res["turns"] == 2


def test_hermes_agent_skill_creation_and_recall():
    step = 0

    def mock_llm_create(messages, skills, tools):
        nonlocal step
        step += 1
        if step == 1:
            return {
                "response": "Creating python skill",
                "tool_call": {
                    "name": "create_skill",
                    "args": {
                        "name": "python_debug",
                        "description": "Debug Python scripts",
                        "procedure": "Check tracebacks and test assertions"
                    }
                }
            }
        else:
            return {
                "response": "Skill created successfully.",
                "tool_call": None
            }

    agent = HermesAgent(mock_llm_create)
    res = agent.run("Please learn how to debug python")
    assert "python_debug" in agent.memory.skills
    assert res["total_skills"] == 1

    def mock_llm_recall(messages, skills, tools):
        assert len(skills) > 0
        assert skills[0]["name"] == "python_debug"
        return {"response": "Using python_debug skill to fix the bug.", "tool_call": None}

    agent.llm_fn = mock_llm_recall
    res2 = agent.run("I need python debugging help")
    assert res2["skills_recalled"] == ["python_debug"]
    assert agent.memory.skills["python_debug"].usage_count == 1
