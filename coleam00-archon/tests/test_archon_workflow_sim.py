import sys
import os

# Ensure tests/ directory exists and sys.path includes scripts/
os.makedirs(os.path.dirname(__file__), exist_ok=True)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../scripts")))

from archon_workflow_sim import WorkflowEngine, WorkflowStep, create_sdlc_workflow


def test_fake_llm_execution():
    responses = {
        "plan": "Plan generated: 3 files to modify.",
        "implement": "Implementation complete: tests added.",
        "review": "Review passed: 100% test coverage.",
        "merge": "PR merged successfully."
    }

    def fake_llm(prompt: str) -> str:
        for key in responses:
            if key in prompt:
                return responses[key]
        return "OK"

    engine = create_sdlc_workflow(llm_fn=fake_llm)
    
    # Run with approval provided for the review gate
    approvals = {"review": True}
    result = engine.run(context={"issue": "Fix login bug"}, approvals=approvals)

    assert result["status"] == "success"
    assert len(engine.event_log) > 0
    assert engine.event_log[0]["step"] == "plan"
    assert engine.event_log[0]["type"] == "step_started"
    assert "Plan generated" in result["context"]["plan_output"]


def test_human_on_the_loop_pause():
    def fake_llm(prompt: str) -> str:
        return "Simulated output"

    engine = create_sdlc_workflow(llm_fn=fake_llm)
    
    # Run without providing approval for review step
    result = engine.run(context={"issue": "Add feature"}, approvals={})

    assert result["status"] == "paused"
    assert result["paused_at"] == "review"
    assert len(engine.attention_queue) == 1
    assert engine.attention_queue[0]["step"] == "review"
    assert "Approval required" in engine.attention_queue[0]["reason"]
