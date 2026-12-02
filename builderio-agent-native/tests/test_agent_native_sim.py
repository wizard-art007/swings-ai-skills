import json
import sys
import os

# Ensure scripts/ is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../scripts')))

from agent_native_sim import AgentNativeRuntime, ActionRegistry


def test_action_registry_execution():
    registry = ActionRegistry()
    
    def add_numbers(a: int, b: int) -> int:
        return a + b

    registry.register(
        name="add_numbers",
        description="Adds two numbers together",
        handler=add_numbers,
        schema={"a": "number", "b": "number"}
    )

    tools = registry.get_tool_definitions()
    assert len(tools) == 1
    assert tools[0]["name"] == "add_numbers"

    result = registry.execute("add_numbers", {"a": 3, "b": 5})
    assert result == 8


def test_agent_native_runtime_loop():
    # Define a script of fake LLM responses simulating tool use then final response
    def fake_llm(history, tools):
        # If no tool has been called yet, request tool execution
        if not any(msg["role"] == "tool" for msg in history):
            return json.dumps({
                "action": "calculate_area",
                "arguments": {"width": 4, "height": 5}
            })
        else:
            return "The calculated area of the rectangle is 20 square units."

    runtime = AgentNativeRuntime(llm_response_generator=fake_llm)

    def calculate_area(width: int, height: int) -> int:
        return width * height

    runtime.register_action(
        name="calculate_area",
        description="Calculates area from width and height",
        handler=calculate_area,
        schema={"width": "number", "height": "number"}
    )

    history = runtime.run("Please calculate the area of a 4x5 rectangle.")

    # Verify conversation flow
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"
    assert "calculate_area" in history[1]["content"]
    assert history[2]["role"] == "tool"
    
    tool_content = json.loads(history[2]["content"])
    assert tool_content["status"] == "success"
    assert tool_content["result"] == 20

    assert history[3]["role"] == "assistant"
    assert "20 square units" in history[3]["content"]
