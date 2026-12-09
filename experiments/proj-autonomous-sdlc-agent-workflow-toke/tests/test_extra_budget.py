import sys
sys.path.insert(0, 'src')

from app.budget_guard import estimate_stage_budget


def test_empty_stages():
    report = estimate_stage_budget([], max_budget=100)
    assert report["within_budget"] is True
    assert report["total_tokens"] == 0
    assert report["stage_tokens"] == {}
    assert report["max_budget"] == 100


def test_none_stages():
    report = estimate_stage_budget(None, max_budget=100)
    assert report["within_budget"] is True
    assert report["total_tokens"] == 0


def test_boundary_budget():
    stages = [{"stage": "s1", "prompt": "Short test."}]
    report1 = estimate_stage_budget(stages, max_budget=1000)
    tokens = report1["total_tokens"]

    report_exact = estimate_stage_budget(stages, max_budget=tokens)
    assert report_exact["within_budget"] is True

    report_short = estimate_stage_budget(stages, max_budget=tokens - 1)
    assert report_short["within_budget"] is False


def test_messages_format():
    stages = [
        {
            "stage": "planning",
            "messages": [{"role": "system", "content": "You are an architect."},
                         {"role": "user", "content": "Plan the database schema."}]
        }
    ]
    report = estimate_stage_budget(stages, max_budget=1000)
    assert report["within_budget"] is True
    assert report["stage_tokens"]["planning"] > 0
