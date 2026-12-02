import sys
import xml.etree.ElementTree as ET
import pytest

sys.path.insert(0, 'src')


def test_generate_pipeline_bpmn_basic():
    from app.bpmn_mapper import build_pipeline_bpmn

    steps = ["Build docker image", "Run vulnerability scan", "Deploy to staging", "Run smoke tests"]
    bpmn_xml = build_pipeline_bpmn(steps)
    assert "<" in bpmn_xml
    assert "Build docker image" in bpmn_xml
    assert "process" in bpmn_xml.lower()

    root = ET.fromstring(bpmn_xml)
    assert root is not None


def test_fallback_bpmn():
    from app.bpmn_mapper import generate_custom_bpmn_xml

    steps = ["Task 1", "Task 2"]
    xml_str = generate_custom_bpmn_xml(steps)
    assert "<" in xml_str
    assert "Task 1" in xml_str
    assert "Task 2" in xml_str

    root = ET.fromstring(xml_str)
    assert root is not None


def test_empty_steps():
    from app.bpmn_mapper import build_pipeline_bpmn

    bpmn_xml = build_pipeline_bpmn([])
    assert "<" in bpmn_xml
    assert "process" in bpmn_xml.lower()
    root = ET.fromstring(bpmn_xml)
    assert root is not None


def test_dict_steps():
    from app.bpmn_mapper import build_pipeline_bpmn

    steps = [{"name": "Step A"}, {"step": "Step B"}]
    bpmn_xml = build_pipeline_bpmn(steps)
    assert "Step A" in bpmn_xml
    assert "Step B" in bpmn_xml
    root = ET.fromstring(bpmn_xml)
    assert root is not None
