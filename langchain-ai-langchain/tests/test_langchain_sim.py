import sys
import pytest

sys.path.insert(0, 'scripts')

from langchain_sim import PromptTemplate, Tool, ToolRegistry, AgentEngine, Message


def test_prompt_template():
    template = PromptTemplate("Hello {name}, welcome to {place}!")
    result = template.format(name="Alice", place="Wonderland")
    assert result == "Hello Alice, welcome to Wonderland!"


def test_tool_execution():
    def add(a: int, b: int) -> int:
        return a + b

    tool = Tool(name="add", description="Add two numbers", func=add)
    assert tool.run(a=3, b=5) == "8"

    def cause_error():
        raise ValueError("Something went wrong")

    err_tool = Tool(name="err", description="Error tool", func=cause_error)
    assert "Error executing tool 'err'" in err_tool.run()


def test_tool_registry():
    registry = ToolRegistry()
    registry.register("calculator", "Calculates expressions", lambda expr: "42")

    assert registry.get("calculator") is not None
    assert registry.get("nonexistent") is None

    tools_list = registry.list_tools()
    assert len(tools_list) == 1
    assert tools_list[0]["name"] == "calculator"


def test_agent_engine_direct_response():
    def fake_llm(messages, tools):
        return {"content": "Hello! How can I help you today?"}

    engine = AgentEngine(llm=fake_llm, system_prompt="System instructions.")
    result = engine.run("Hi")
    assert result == "Hello! How can I help you today?"
    assert len(engine.messages) == 3  # system, human, ai
    assert engine.messages[0].role == "system"
    assert engine.messages[1].role == "human"
    assert engine.messages[2].role == "ai"


def test_agent_engine_with_tool_call():
    def fake_llm(messages, tools):
        has_tool_response = any(m["role"] == "tool" for m in messages)
        if not has_tool_response:
            return {
                "content": "Let me calculate that.",
                "tool_calls": [
                    {
                        "id": "call_123",
                        "name": "multiply",
                        "args": {"x": 6, "y": 7}
                    }
                ]
            }
        else:
            tool_msg = next(m for m in messages if m["role"] == "tool")
            return {"content": f"The answer is {tool_msg['content']}."}

    registry = ToolRegistry()
    registry.register("multiply", "Multiplies x and y", lambda x, y: x * y)

    engine = AgentEngine(llm=fake_llm, tools=registry)
    output = engine.run("What is 6 times 7?")

    assert output == "The answer is 42."
    assert len(engine.messages) == 5  # system, human, ai (tool_call), tool, ai (final)
    assert engine.messages[3].role == "tool"
    assert engine.messages[3].content == "42"


def test_agent_engine_missing_tool():
    def fake_llm(messages, tools):
        has_tool_response = any(m["role"] == "tool" for m in messages)
        if not has_tool_response:
            return {
                "content": "",
                "tool_calls": [{"id": "call_1", "name": "unknown_tool", "args": {}}]
            }
        else:
            tool_msg = next(m for m in messages if m["role"] == "tool")
            return {"content": f"Failed: {tool_msg['content']}"}

    engine = AgentEngine(llm=fake_llm)
    output = engine.run("Do something")
    assert "Error: Tool 'unknown_tool' not found." in output


def test_agent_engine_max_iterations():
    def fake_llm(messages, tools):
        return {
            "content": "Looping...",
            "tool_calls": [{"id": "call_loop", "name": "dummy", "args": {}}]
        }

    registry = ToolRegistry()
    registry.register("dummy", "dummy tool", lambda: "ok")

    engine = AgentEngine(llm=fake_llm, tools=registry)
    output = engine.run("Loop forever", max_iterations=2)
    assert output == "Max iterations reached without final answer."
