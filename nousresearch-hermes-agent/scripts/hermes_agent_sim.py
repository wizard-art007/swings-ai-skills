"""
Hermes Agent Simulation (NousResearch/hermes-agent core technique).
Demonstrates an agent loop with tool calling, persistent memory/user modeling,
and skill acquisition/self-improvement from completed tasks.
"""

from typing import Callable, List, Dict, Any, Optional

class Skill:
    def __init__(self, name: str, description: str, procedure: str):
        self.name = name
        self.description = description
        self.procedure = procedure
        self.usage_count = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "procedure": self.procedure,
            "usage_count": self.usage_count
        }


class MemoryStore:
    def __init__(self):
        self.user_profile: Dict[str, Any] = {}
        self.session_history: List[Dict[str, str]] = []
        self.skills: Dict[str, Skill] = {}

    def add_skill(self, skill: Skill):
        self.skills[skill.name] = skill

    def find_relevant_skills(self, query: str) -> List[Skill]:
        query_words = set(query.lower().split())
        matched = []
        for skill in self.skills.values():
            skill_words = set((skill.name + " " + skill.description).lower().split())
            if query_words & skill_words:
                matched.append(skill)
        return matched

    def record_turn(self, role: str, content: str):
        self.session_history.append({"role": role, "content": content})


class HermesAgent:
    """
    Agent with built-in tool execution, memory management, and self-improving skill creation.
    """
    def __init__(
        self,
        llm_fn: Callable[[List[Dict[str, str]], List[Dict[str, Any]], List[Dict[str, Any]]], Dict[str, Any]],
        memory: Optional[MemoryStore] = None
    ):
        self.llm_fn = llm_fn
        self.memory = memory or MemoryStore()
        self.tools: Dict[str, Dict[str, Any]] = {}
        self._register_default_tools()

    def _register_default_tools(self):
        self.register_tool("save_user_fact", "Save a fact about the user", self._tool_save_user_fact)
        self.register_tool("create_skill", "Create and store a new skill for future use", self._tool_create_skill)

    def register_tool(self, name: str, description: str, fn: Callable):
        self.tools[name] = {
            "name": name,
            "description": description,
            "fn": fn
        }

    def _tool_save_user_fact(self, key: str, value: Any) -> str:
        self.memory.user_profile[key] = value
        return f"Saved fact: {key} = {value}"

    def _tool_create_skill(self, name: str, description: str, procedure: str) -> str:
        skill = Skill(name=name, description=description, procedure=procedure)
        self.memory.add_skill(skill)
        return f"Created skill: {name}"

    def run(self, user_input: str, max_turns: int = 5) -> Dict[str, Any]:
        """
        Executes a multi-turn reasoning loop for user input.
        llm_fn expected response dict structure:
        {
            "response": str,
            "tool_call": Optional[dict]  # {"name": str, "args": dict}
        }
        """
        self.memory.record_turn("user", user_input)

        relevant_skills = self.memory.find_relevant_skills(user_input)
        for s in relevant_skills:
            s.usage_count += 1

        turns_executed = 0
        final_response = ""

        while turns_executed < max_turns:
            turns_executed += 1
            available_tools_schema = [
                {"name": t["name"], "description": t["description"]}
                for t in self.tools.values()
            ]
            skills_schema = [s.to_dict() for s in relevant_skills]

            llm_result = self.llm_fn(
                self.memory.session_history,
                skills_schema,
                available_tools_schema
            )

            tool_call = llm_result.get("tool_call")
            text_response = llm_result.get("response", "")

            if tool_call:
                t_name = tool_call.get("name")
                t_args = tool_call.get("args", {})
                if t_name in self.tools:
                    tool_output = self.tools[t_name]["fn"](**t_args)
                    self.memory.record_turn("assistant", f"[Tool Execution: {t_name}] {text_response}")
                    self.memory.record_turn("tool_output", str(tool_output))
                else:
                    self.memory.record_turn("tool_output", f"Error: Tool {t_name} not found")
            else:
                final_response = text_response
                self.memory.record_turn("assistant", final_response)
                break

        return {
            "response": final_response,
            "turns": turns_executed,
            "skills_recalled": [s.name for s in relevant_skills],
            "user_profile": dict(self.memory.user_profile),
            "total_skills": len(self.memory.skills)
        }
