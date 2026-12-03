import sys
sys.path.insert(0, 'src')
from app.triage import estimate_analysis_cost

def test_estimate_analysis_cost():
    context = {'files': ['src/pipeline.py'], 'changes': ['raise Exception']}
    cost = estimate_analysis_cost(context, model='gpt-4')
    assert cost['tokens'] > 0
    assert cost['model'] == 'gpt-4'
