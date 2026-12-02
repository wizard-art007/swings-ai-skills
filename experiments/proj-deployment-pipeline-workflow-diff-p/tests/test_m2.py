import sys
import pytest

sys.path.insert(0, 'src')

def test_generate_pipeline_bpmn():
    from app.bpmn_mapper import build_pipeline_bpmn

    steps = ["Build docker image", "Run vulnerability scan", "Deploy to staging", "Run smoke tests"]
    bpmn_xml = build_pipeline_bpmn(steps)
    assert "<" in bpmn_xml
    assert "Build docker image" in bpmn_xml or "Step 1" in bpmn_xml
    assert "process" in bpmn_xml.lower()