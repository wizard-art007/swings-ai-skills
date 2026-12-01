import sys
import pytest

sys.path.insert(0, 'src')
from app.arch_spec import generate_arch_diagram


def test_generate_arch_diagram_plantuml():
    spec_text = '# Architecture\nA -> B\nB -> C'
    result = generate_arch_diagram(spec_text, engine='plantuml', kind='sequence')
    assert isinstance(result, dict)
    assert 'diagram' in result
    assert 'lines' in result
    assert result['engine'] == 'plantuml'
    assert len(result['lines']) >= 2
