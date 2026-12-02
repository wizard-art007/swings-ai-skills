import sys
sys.path.insert(0, 'src')
from app.browser_flow import generate_browser_diagram

def test_generate_browser_diagram():
    spec = {'steps': ['Open login', 'Submit form', 'Check dashboard']}
    diagram = generate_browser_diagram(spec, format='mermaid')
    assert isinstance(diagram, str)
    assert len(diagram) > 0
