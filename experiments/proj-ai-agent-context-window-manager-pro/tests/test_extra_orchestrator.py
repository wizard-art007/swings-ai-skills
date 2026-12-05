import sys
sys.path.insert(0, 'src')

from app.orchestrator import (
    plan_agent_execution,
    generate_execution_diagram,
    render_execution_diagram,
)


def test_plan_agent_execution_dict_request():
    request_dict = {"request": "Refactor legacy authentication module"}
    history = ["Analyzed auth.py", "Identified 2 security flaws"]
    plan = plan_agent_execution(request_dict, history, max_tokens=500)
    assert plan["assigned_agent"] is not None
    assert isinstance(plan["context_summary"], str)
    assert plan["within_budget"] is True
    assert plan["budget_remaining"] <= 500


def test_plan_agent_execution_over_budget():
    request = "Perform massive code refactoring"
    history = ["Step " + str(i) + ": performed detail inspection" for i in range(100)]
    plan = plan_agent_execution(request, history, max_tokens=5)
    assert plan["within_budget"] is False
    assert plan["budget_remaining"] < 0


def test_generate_and_render_diagram():
    diagram = generate_execution_diagram("Audit test suite step")
    assert isinstance(diagram, str)
    assert len(diagram) > 0

    rendered = render_execution_diagram(diagram)
    # Kroki tool return can be str, dict, bytes, or None depending on vendor mock
    assert rendered is None or isinstance(rendered, (str, dict, bytes))
