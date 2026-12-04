import sys
sys.path.insert(0, 'src')
from app.pipeline_generator import generate_pipeline_diagrams

def test_generate_pipeline_diagrams():
    pipeline_data = {'stages': ['Build', 'Test', 'Publish']}
    diagrams = generate_pipeline_diagrams(pipeline_data)
    assert 'mermaid' in diagrams
    assert 'drawio_source' in diagrams
    assert 'Build' in diagrams['mermaid']
