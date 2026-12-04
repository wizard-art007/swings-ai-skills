import sys
sys.path.insert(0, 'src')
from app.pipeline_mapper import generate_bpmn_xml

def test_generate_bpmn_xml():
    process_desc = "Start -> Validate -> Deploy -> End"
    xml = generate_bpmn_xml(process_desc)
    assert xml.startswith('<?xml')
    assert 'bpmn:process' in xml
    assert 'Validate' in xml
