import sys
sys.path.insert(0, 'src')
from app.pipeline_budget import estimate_stage_tokens

def test_estimate_stage_tokens():
    messages = [{'role': 'system', 'content': 'Deploy step verification'}, {'role': 'user', 'content': 'Check gate status'}]
    tokens = estimate_stage_tokens(messages, 'gpt-4')
    assert isinstance(tokens, int)
    assert tokens > 0
