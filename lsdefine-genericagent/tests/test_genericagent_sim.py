import sys

sys.path.insert(0, 'scripts')

from genericagent_sim import Skill, SkillTree, ToolRegistry, GenericAgentSim


def test_skill_serialization():
    skill = Skill("deploy_app", "Deploys application", [{"tool": "build", "args": {}}])
    assert skill.name == "deploy_app"
    data = skill.to_dict()
    assert data["name"] == "deploy_app"
    restored = Skill.from_dict(data)
    assert restored.name == "deploy_app"
    assert restored.description == "Deploys application"


def test_tool_registry_execution():
    registry = ToolRegistry()
    registry.register("echo", lambda msg: f"Echo: {msg}")
    assert "echo" in registry.get_tool_names()
    res = registry.execute("echo", msg="hello")
    assert res == "Echo: hello"


def test_agent_evolution_and_skill_reuse():
    registry = ToolRegistry()
    logs = []
    registry.register("write_log", lambda content: logs.append(content) or "OK")

    skill_tree = SkillTree()
    llm_call_count = [0]

    def mock_llm(task, available_tools):
        llm_call_count[0] += 1
        return {
            "steps": [
                {"tool": "write_log", "args": {"content": "step 1"}},
                {"tool": "write_log", "args": {"content": "step 2"}}
            ],
            "new_skill_name": "log_workflow",
            "new_skill_desc": "Logs two steps sequentially"
        }

    agent = GenericAgentSim(llm_fn=mock_llm, tools=registry, skill_tree=skill_tree)

    # First run: should call LLM, execute atomic tools, and evolve a new skill
    res1 = agent.run("Perform log_workflow sequence")
    assert res1["status"] == "success"
    assert res1["skill_used"] is None
    assert res1["skill_created"] == "log_workflow"
    assert llm_call_count[0] == 1
    assert "log_workflow" in skill_tree.list_skills()
    assert logs == ["step 1", "step 2"]

    # Second run with matching query: reuses skill directly without extra LLM plan
    res2 = agent.run("Perform log_workflow sequence again")
    assert res2["status"] == "success"
    assert res2["skill_used"] == "log_workflow"
    assert res2["skill_created"] is None
    assert llm_call_count[0] == 1
    assert logs == ["step 1", "step 2", "step 1", "step 2"]
