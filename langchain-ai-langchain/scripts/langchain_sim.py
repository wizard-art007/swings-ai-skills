"""
langchain_sim.py - Offline simulator of LangChain core agent architecture.

Demonstrates:
- PromptTemplate formatting
- Message history tracking (System, Human, AI, Tool)
- Tool registry and execution
- ReAct / Tool-calling Agent loop using a mock/fake LLM function.
"""

from dataclasses import dataclass
from typing import Callable, Dict, List, Any, Optional
import json


@dataclass
class Message:
    role: str  # 'system', 'human', 'ai', 'tool'
    content: str
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_call_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        data = {"role": self.role, "content": self.content}
        if self.tool_calls is not None:
            data["tool_calls"] = self.tool_calls
        if self.tool_call_id is not None:
            data["tool_call_id"] = self.tool_call_id
        return data


class PromptTemplate:
    """Simple template class for building dynamic prompts."""

    def __init__(self, template: str, input_variables: Optional[List[str]] = None):
        self.template = template
        self.input_variables = input_variables or []

    def format(self, **kwargs) -> str:
        return self.template.format(**kwargs)


class Tool:
    """Wrapper for a runnable tool function."""

    def __init__(self, name: str, description: str, func: Callable[..., Any]):
        self.name = name
        self.description = description
        self.func = func

    def run(self, **kwargs) -> str:
        try:
            result = self.func(**kwargs)
            if isinstance(result, (dict, list)):
                return json.dumps(result)
            return str(result)
        except Exception as e:
            return f"Error executing tool '{self.name}': {str(e)}"

    def to_dict(self) -> Dict[str, str]:
        return {"name": self.name, "description": self.description}


class ToolRegistry:
    """Registry to manage available tools."""

    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(self, name: str, description: str, func: Callable[..., Any]) -> None:
        self._tools[name] = Tool(name=name, description=description, func=func)

    def get(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)

    def list_tools(self) -> List[Dict[str, str]]:
        return [tool.to_dict() for tool in self._tools.values()]


class AgentEngine:
    """
    Offline agent executor orchestrating messages, mock LLM, and tool invocations.
    """

    def __init__(
        self,
        llm: Callable[[List[Dict[str, Any]], List[Dict[str, str]]], Dict[str, Any]],
        system_prompt: str = "You are a helpful assistant.",
        tools: Optional[ToolRegistry] = None,
    ):
        self.llm = llm
        self.system_prompt = system_prompt
        self.tools = tools or ToolRegistry()
        self.messages: List[Message] = []
        if system_prompt:
            self.messages.append(Message(role="system", content=system_prompt))

    def reset(self) -> None:
        self.messages = []
        if self.system_prompt:
            self.messages.append(Message(role="system", content=self.system_prompt))

    def run(self, user_input: str, max_iterations: int = 5) -> str:
        self.messages.append(Message(role="human", content=user_input))

        for _ in range(max_iterations):
            formatted_messages = [m.to_dict() for m in self.messages]
            available_tools = self.tools.list_tools()

            response = self.llm(formatted_messages, available_tools)

            tool_calls = response.get("tool_calls")
            content = response.get("content", "")

            if tool_calls:
                ai_msg = Message(role="ai", content=content, tool_calls=tool_calls)
                self.messages.append(ai_msg)

                for call in tool_calls:
                    call_id = call.get("id", "call_0")
                    tool_name = call.get("name")
                    args = call.get("args", {})

                    tool = self.tools.get(tool_name)
                    if tool:
                        tool_result = tool.run(**args)
                    else:
                        tool_result = f"Error: Tool '{tool_name}' not found."

                    self.messages.append(
                        Message(role="tool", content=tool_result, tool_call_id=call_id)
                    )
            else:
                ai_msg = Message(role="ai", content=content)
                self.messages.append(ai_msg)
                return content

        return "Max iterations reached without final answer."
