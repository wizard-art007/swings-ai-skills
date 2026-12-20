import sys
import os

# Ensure src is in path for offline testing
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from langchain_eval import WorkflowStep, ChainEvaluator

def test_workflow_step_execution():
    step = WorkflowStep(name="ParseInput", weight=5.5, secure=True)
    res = step.execute()
    assert res["step"] == "ParseInput"
    assert res["status"] == "passed"
    assert res["secure"] is True

def test_chain_evaluator_removal_recommendation():
    evaluator = ChainEvaluator()
    evaluator.add_step(WorkflowStep("LoadData", 2.0))
    evaluator.add_step(WorkflowStep("Validate", 3.0))

    result = evaluator.evaluate_necessity()
    assert result["total_steps"] == 2
    assert result["needs_langchain"] is False
    assert "REMOVE_SKILL" in result["recommendation"]

def test_workflow_diagram_generation():
    evaluator = ChainEvaluator()
    evaluator.add_step(WorkflowStep("StepA", 1.0))
    evaluator.add_step(WorkflowStep("StepB", 2.0))

    diagram_code = evaluator.generate_workflow_diagram()
    assert isinstance(diagram_code, str)
    assert len(diagram_code) > 0
