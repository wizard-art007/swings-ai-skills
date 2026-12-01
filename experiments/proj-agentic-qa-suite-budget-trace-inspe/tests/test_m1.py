import sys
sys.path.insert(0, 'src')
from app.router_budget import analyze_prompts_and_budget

def test_analyze_prompts_and_budget():
    prompts = ['Find the bug in this python function', 'Draw system diagram']
    res = analyze_prompts_and_budget(prompts, model='gpt-4')
    assert 'routes' in res
    assert len(res['routes']) == 2
    assert res['total_tokens'] > 0
    assert 'agent_type' in res['routes'][0]
