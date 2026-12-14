import sys
sys.path.insert(0, 'src')

from app.budget_guard import estimate_stage_budget

def test_estimate_stage_budget_within_limit():
    stages = [
        {"stage": "requirements", "prompt": "Define user login API specs."},
        {"stage": "architecture", "prompt": "Design JWT authentication components."}
    ]
    report = estimate_stage_budget(stages, max_budget=500, model="gpt-4")
    assert report["within_budget"] is True
    assert report["total_tokens"] > 0
    assert "requirements" in report["stage_tokens"]
    assert "architecture" in report["stage_tokens"]
    assert report["stage_tokens"]["requirements"] > 0

def test_estimate_stage_budget_exceeded():
    stages = [
        {"stage": "large_prompt", "prompt": "word " * 300}
    ]
    report = estimate_stage_budget(stages, max_budget=50, model="gpt-4")
    assert report["within_budget"] is False
    assert report["total_tokens"] > report["max_budget"]
