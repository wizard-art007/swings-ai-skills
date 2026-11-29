import sys
sys.path.insert(0, 'src')
from app.router_budget import analyze_prompts_and_budget


def test_routes_have_expected_keys():
    res = analyze_prompts_and_budget(['Fix this bug', 'Write a test'], model='gpt-4')
    for route in res['routes']:
        assert 'prompt' in route
        assert 'agent_type' in route
        assert 'tokens' in route
        assert route['tokens'] > 0


def test_total_tokens_is_sum():
    res = analyze_prompts_and_budget(['a', 'bb', 'ccc'], model='gpt-4')
    expected = sum(r['tokens'] for r in res['routes'])
    assert res['total_tokens'] == expected


def test_empty_prompts():
    res = analyze_prompts_and_budget([], model='gpt-4')
    assert res['routes'] == []
    assert res['total_tokens'] == 0
