import sys
sys.path.insert(0, 'src')
from app.pipeline_budget import generate_pipeline_flow

def test_generate_pipeline_flow():
    mermaid_code = generate_pipeline_flow('Build stage -> Test stage -> Deploy stage')
    assert isinstance(mermaid_code, str)
    assert 'graph' in mermaid_code.lower() or 'sequenceDiagram' in mermaid_code or 'flowchart' in mermaid_code.lower()
