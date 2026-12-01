import sys
sys.path.insert(0, 'src')
from app.arch_spec import generate_arch_diagram

def test_generate_arch_diagram():
    spec_text = '# System Architecture\nFrontend -> APIGateway\nAPIGateway -> OrderService'
    result = generate_arch_diagram(spec_text, engine='mermaid', kind='flowchart')
    assert isinstance(result, dict)
    assert 'diagram' in result
    assert 'lines' in result
    assert result['engine'] == 'mermaid'
    assert 'APIGateway' in result['diagram'] or 'OrderService' in result['diagram']
    assert len(result['lines']) >= 2
