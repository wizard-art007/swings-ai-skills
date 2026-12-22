import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from trace_viewer import TraceViewer

def test_trace_viewer_parsing():
    sample_trace = '{"steps": [{"actor": "User", "action": "query"}, {"actor": "Agent", "action": "respond"}]}'
    viewer = TraceViewer(sample_trace)
    assert len(viewer.steps) == 2
    
    summary = viewer.get_summary()
    assert isinstance(summary, str)
    
    diagram = viewer.generate_sequence_diagram()
    assert isinstance(diagram, str)
    assert "sequenceDiagram" in diagram

def test_trace_viewer_invalid_json():
    with pytest.raises(ValueError):
        TraceViewer("not valid json")

def test_trace_viewer_list_input():
    sample_list = [{"step": "initialize"}, {"step": "run"}]
    viewer = TraceViewer(str(sample_list).replace("'", '"'))
    report = viewer.export_report()
    assert report["total_steps"] == 2
    assert "mermaid_diagram" in report
