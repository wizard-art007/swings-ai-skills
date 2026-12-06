import sys
sys.path.insert(0, 'src')
from app.router import dispatch_and_budget

def test_dispatch_and_budget():
    prompts = [
        {"id": "p1", "text": "Can you analyze this SQL query performance?"},
        {"id": "p2", "text": "Write a unit test for the authentication module."}
    ]
    result = dispatch_and_budget(prompts, model="gpt-4")
    assert "routes" in result
    assert len(result["routes"]) == 2
    assert "total_tokens" in result
    assert isinstance(result["total_tokens"], int)
    assert result["total_tokens"] > 0
