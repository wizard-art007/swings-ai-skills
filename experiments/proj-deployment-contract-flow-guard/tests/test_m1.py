import sys
sys.path.insert(0, 'src')
from app.pipeline_doc import generate_pipeline_bpmn

def test_generate_pipeline_bpmn():
    description = "Start -> Build -> Test -> Deploy -> End"
    result = generate_pipeline_bpmn(description)
    assert isinstance(result, str)
    assert 'bpmn:process' in result
    assert 'Build' in result
    assert 'Deploy' in result
