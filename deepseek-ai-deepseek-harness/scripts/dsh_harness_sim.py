"""
DeepSeek Harness (dsh) Plugin Simulator.

Captures the 'everything-is-a-plugin' architecture of DeepSeek Harness (dsh),
providing pluggable agent lifecycles, tool management, and composable plugin hooks.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


@dataclass
class Tool:
    name: str
    description: str
    func: Callable[..., Any]


@dataclass
class StepResult:
    step_num: int
    prompt: str
    llm_response: str
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    tool_outputs: List[Dict[str, Any]] = field(default_factory=list)
    final_output: Optional[str] = None


class BasePlugin:
    """Base class for plugins in the DeepSeek Harness architecture."""
    name: str = "base_plugin"

    def on_plugin_load(self, harness: "DSHHarness") -> None:
        """Called when plugin is attached to harness."""
        pass

    def on_step_start(self, step_num: int, context: Dict[str, Any]) -> None:
        """Called before an execution step."""
        pass

    def on_tool_call(self, tool_name: str, kwargs: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Intercept tool calls. Return dict to override execution, or None to pass through."""
        return None

    def on_step_end(self, step_result: StepResult) -> None:
        """Called after an execution step."""
        pass


class LoggingPlugin(BasePlugin):
    """Plugin that logs agent step activity."""
    name: str = "logger"

    def __init__(self):
        self.logs: List[str] = []

    def on_plugin_load(self, harness: "DSHHarness") -> None:
        self.logs.append("Logger initialized")

    def on_step_start(self, step_num: int, context: Dict[str, Any]) -> None:
        self.logs.append(f"Starting step {step_num}")

    def on_step_end(self, step_result: StepResult) -> None:
        self.logs.append(f"Completed step {step_result.step_num}")


class ToolGuardPlugin(BasePlugin):
    """Plugin that blocks or mocks disallowed tool execution."""
    name: str = "guard"

    def __init__(self, blocked_tools: Optional[List[str]] = None):
        self.blocked_tools = set(blocked_tools or [])

    def on_tool_call(self, tool_name: str, kwargs: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if tool_name in self.blocked_tools:
            return {"status": "error", "message": f"Tool '{tool_name}' blocked by policy"}
        return None


class DSHHarness:
    """Agent Harness managing plugins, tools, execution lifecycle, and context state."""

    def __init__(self):
        self.plugins: Dict[str, BasePlugin] = {}
        self.tools: Dict[str, Tool] = {}
        self.context: Dict[str, Any] = {"history": [], "metadata": {}}
        self.events: List[str] = []

    def use(self, plugin: BasePlugin) -> "DSHHarness":
        """Attach a plugin to the harness."""
        self.plugins[plugin.name] = plugin
        self.events.append(f"plugin_loaded:{plugin.name}")
        plugin.on_plugin_load(self)
        return self

    def register_tool(self, name: str, description: str, func: Callable[..., Any]) -> None:
        """Register a tool available to the agent."""
        self.tools[name] = Tool(name=name, description=description, func=func)
        self.events.append(f"tool_registered:{name}")

    def call_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a tool, allowing plugins to intercept execution."""
        if tool_name not in self.tools:
            raise KeyError(f"Tool '{tool_name}' is not registered.")

        for plugin in self.plugins.values():
            intercepted = plugin.on_tool_call(tool_name, kwargs)
            if intercepted is not None:
                return intercepted

        return self.tools[tool_name].func(**kwargs)

    def run(
        self,
        prompt: str,
        fake_llm: Callable[[List[Dict[str, Any]], List[Dict[str, Any]]], Dict[str, Any]],
        max_steps: int = 5
    ) -> StepResult:
        """
        Executes the agent task loop using plugins and mock LLM calls.
        """
        messages = [{"role": "user", "content": prompt}]
        tools_schema = [{"name": t.name, "description": t.description} for t in self.tools.values()]

        last_step_result = StepResult(step_num=0, prompt=prompt, llm_response="")

        for step in range(1, max_steps + 1):
            for plugin in self.plugins.values():
                plugin.on_step_start(step, self.context)

            response = fake_llm(messages, tools_schema)
            thought = response.get("thought", "")

            if "final_answer" in response:
                final_text = response["final_answer"]
                messages.append({"role": "assistant", "content": f"{thought}\n{final_text}"})
                last_step_result = StepResult(
                    step_num=step,
                    prompt=prompt,
                    llm_response=thought,
                    final_output=final_text
                )
                for plugin in self.plugins.values():
                    plugin.on_step_end(last_step_result)
                break

            tool_call = response.get("tool_call")
            if tool_call:
                tool_name = tool_call["name"]
                tool_args = tool_call.get("args", {})

                output = self.call_tool(tool_name, **tool_args)

                messages.append({"role": "assistant", "content": f"{thought}\nTool: {tool_name}"})
                messages.append({"role": "tool", "name": tool_name, "content": str(output)})

                last_step_result = StepResult(
                    step_num=step,
                    prompt=prompt,
                    llm_response=thought,
                    tool_calls=[tool_call],
                    tool_outputs=[{"name": tool_name, "result": output}]
                )
                for plugin in self.plugins.values():
                    plugin.on_step_end(last_step_result)
            else:
                last_step_result = StepResult(
                    step_num=step,
                    prompt=prompt,
                    llm_response=thought,
                    final_output=thought
                )
                for plugin in self.plugins.values():
                    plugin.on_step_end(last_step_result)
                break

        self.context["history"].extend(messages)
        return last_step_result
