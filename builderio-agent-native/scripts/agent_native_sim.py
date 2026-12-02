"""Offline simulation of BuilderIO/agent-native shared actions and agent execution loop.

Captures the core technique: defining shared actions that serve both as agent tools
and UI/code handlers, executed within an agent loop with structured validation
and fake LLM response sequences.
"""

import json
from typing import Any, Callable, Dict, List, Optional


class ActionRegistry:
    """Registry for shared actions (callable by both agent as tools and UI/code)."""

    def __init__(self) -> None:
        self._actions: Dict[str, Dict[str, Any]] = {}

    def register(
        self,
        name: str,
        description: str,
        handler: Callable[..., Any],
        schema: Optional[Dict[str, str]] = None,
    ) -> None:
        self._actions[name] = {
            "description": description,
            "handler": handler,
            "schema": schema or {},
        }

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        tools = []
        for name, info in self._actions.items():
            tools.append({
                "name": name,
                "description": info["description"],
                "parameters": info["schema"],
            })
        return tools

    def execute(self, name: str, arguments: Dict[str, Any]) -> Any:
        if name not in self._actions:
            raise ValueError(f"Action '{name}' not found in registry.")
        handler = self._actions[name]["handler"]
        return handler(**arguments)


class AgentNativeRuntime:
    """Runtime combining shared actions, conversation history, and fake LLM loop."""

    def __init__(self, llm_response_generator: Callable[[List[Dict[str, Any]]], str]) -> None:
        self.registry = ActionRegistry()
        self.llm_response_generator = llm_response_generator
        self.history: List[Dict[str, Any]] = []

    def register_action(
        self,
        name: str,
        description: str,
        handler: Callable[..., Any],
        schema: Optional[Dict[str, str]] = None,
    ) -> None:
        self.registry.register(name, description, handler, schema)

    def run(self, user_prompt: str, max_turns: int = 5) -> List[Dict[str, Any]]:
        self.history.append({"role": "user", "content": user_prompt})
        turn = 0

        while turn < max_turns:
            turn += 1
            tools = self.registry.get_tool_definitions()
            
            # Call fake LLM passing conversation history and available tools
            llm_output = self.llm_response_generator(self.history, tools)
            
            try:
                parsed = json.loads(llm_output)
            except json.JSONDecodeError:
                # Treat as normal assistant message if not JSON action call
                self.history.append({"role": "assistant", "content": llm_output})
                break

            if "action" in parsed:
                action_name = parsed["action"]
                arguments = parsed.get("arguments", {})
                
                self.history.append({
                    "role": "assistant",
                    "content": json.dumps(parsed),
                })

                try:
                    result = self.registry.execute(action_name, arguments)
                    observation = {"status": "success", "result": result}
                except Exception as e:
                    observation = {"status": "error", "message": str(e)}

                self.history.append({
                    "role": "tool",
                    "name": action_name,
                    "content": json.dumps(observation),
                })
            else:
                self.history.append({"role": "assistant", "content": llm_output})
                break

        return self.history
