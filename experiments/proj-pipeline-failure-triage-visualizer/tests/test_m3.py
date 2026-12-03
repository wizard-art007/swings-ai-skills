import sys
sys.path.insert(0, 'src')
from app.triage import generate_failure_flow

def test_generate_failure_flow():
    context = {'files': ['src/pipeline.py'], 'changes': ['raise Exception']}
    mermaid = generate_failure_flow(context)
    assert 'graph TD' in mermaid
    assert 'deploy' in mermaid
    assert 'fail' in mermaid
