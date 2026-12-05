import sys
sys.path.insert(0, 'src')
from app.router import dispatch_and_budget


def test_empty_and_edge_inputs():
    res_empty = dispatch_and_budget([], model="gpt-4")
    assert res_empty["routes"] == []
    assert res_empty["total_tokens"] == 0

    res_none = dispatch_and_budget(None, model="gpt-3.5-turbo")
    assert res_none["routes"] == []
    assert res_none["total_tokens"] == 0


def test_single_prompt_string():
    res = dispatch_and_budget("Optimize database indexing for fast reads", model="gpt-4")
    assert len(res["routes"]) == 1
    assert res["total_tokens"] > 0
    assert res["routes"][0]["text"] == "Optimize database indexing for fast reads"
