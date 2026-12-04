import sys
sys.path.insert(0, 'src')
from app.evaluator import evaluate_agent_workflow

def test_evaluate_agent_workflow():
    prompt = 'Create user profile and log activity'
    sample_output = {'user_id': 'u123', 'status': 'active'}
    pattern = {'user_id': '#string', 'status': '#string'}
    res = evaluate_agent_workflow(prompt, sample_output, pattern)
    assert res['passed'] is True
    assert 'routed_agent' in res
    assert 'erd_schema' in res
