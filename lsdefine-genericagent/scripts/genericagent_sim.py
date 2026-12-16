"""GenericAgent Simulation: A minimal self-evolving autonomous agent helper.

Captures the core concept of GenericAgent:
- Atomic tool execution
- Dynamic Skill Tree (registering, searching, and reusing skills)
- Self-evolving agent loop: LLM task planning, atomic step execution,
  and crystallizing execution paths into reusable skills.
"""

from typing import Callable, Dict, List, Any, Optional


class Skill:
    """Represents a learned reusable skill in the skill tree."""

    def __init__(self, name: str, description: str, steps: List[Dict[str, Any]]):
        self.name = name
        self.description = description
        self.steps = steps

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "steps": self.steps
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Skill":
        return cls(
            name=data["name"],
            description=data["description"],
            steps=data.get("steps", [])
        )


class SkillTree:
    """Manages skill accumulation and retrieval for the agent."""

    def __init__(self):
        self.skills: Dict[str, Skill] = {}

    def add_skill(self, skill: Skill) -> None:
        self.skills[skill.name] = skill

    def find_matching_skill(self, task_query: str) -> Optional[Skill]:
        query_lower = task_query.lower()
        for skill in self.skills.values():
            if skill.name.lower() in query_lower or any(
                word in skill.description.lower() for word in query_lower.split() if len(word) > 3
            ):
                return skill
        return None

    def list_skills(self) -> List[str]:
        return list(self.skills.keys())


class ToolRegistry:
    """Registry of atomic tools available to the agent."""

    def __init__(self):
        self._tools: Dict[str, Callable[..., Any]] = {}

    def register(self, name: str, func: Callable[..., Any]) -> None:
        self._tools[name] = func

    def execute(self, name: str, **kwargs) -> Any:
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' is not registered.")
        return self._tools[name](**kwargs)

    def get_tool_names(self) -> List[str]:
        return list(self._tools.keys())


class GenericAgentSim:
    """Minimal self-evolving agent loop simulation."""

    def __init__(self, llm_fn: Callable[[str, List[str]], Dict[str, Any]],
                 tools: Optional[ToolRegistry] = None,
                 skill_tree: Optional[SkillTree] = None):
        self.llm_fn = llm_fn
        self.tools = tools or ToolRegistry()
        self.skill_tree = skill_tree or SkillTree()

    def run(self, task: str) -> Dict[str, Any]:
        """Execute a task using learned skills or LLM-guided tool loop."""
        execution_log = []

        # 1. Check if an existing skill applies
        existing_skill = self.skill_tree.find_matching_skill(task)
        if existing_skill:
            execution_log.append(f"Reusing skill: {existing_skill.name}")
            for step in existing_skill.steps:
                tool_name = step.get("tool")
                args = step.get("args", {})
                res = self.tools.execute(tool_name, **args)
                execution_log.append(f"Executed tool {tool_name}: {res}")
            return {
                "status": "success",
                "execution_log": execution_log,
                "skill_used": existing_skill.name,
                "skill_created": None,
                "steps_count": len(existing_skill.steps)
            }

        # 2. No matching skill: ask LLM for steps / atomic plan
        llm_response = self.llm_fn(task, self.tools.get_tool_names())
        steps = llm_response.get("steps", [])
        should_evolve_skill = llm_response.get("new_skill_name")

        executed_steps = []
        for step in steps:
            tool_name = step.get("tool")
            args = step.get("args", {})
            res = self.tools.execute(tool_name, **args)
            execution_log.append(f"Executed atomic tool {tool_name}: {res}")
            executed_steps.append({"tool": tool_name, "args": args})

        # 3. If new skill suggested and steps executed, evolve skill tree
        skill_created = None
        if should_evolve_skill and executed_steps:
            new_skill = Skill(
                name=should_evolve_skill,
                description=llm_response.get("new_skill_desc", f"Automated skill for {task}"),
                steps=executed_steps
            )
            self.skill_tree.add_skill(new_skill)
            skill_created = new_skill.name
            execution_log.append(f"Evolved new skill: {new_skill.name}")

        return {
            "status": "success",
            "execution_log": execution_log,
            "skill_used": None,
            "skill_created": skill_created,
            "steps_count": len(executed_steps)
        }
