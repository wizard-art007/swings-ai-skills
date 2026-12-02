import sys
sys.path.insert(0, 'src')
from app.auditor import generate_failure_diagram
def test_generate_failure_diagram():
    spec = {'nodes': [{'id': 'deploy', 'label': 'Deploy'}], 'edges': []}
    diag = generate_failure_diagram(spec)
    assert 'graph' in diag.lower() or 'class' in diag.lower() or 'mermaid' in diag.lower()