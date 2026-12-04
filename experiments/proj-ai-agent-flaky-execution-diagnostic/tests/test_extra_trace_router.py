import sys
import pytest

sys.path.insert(0, "src")
from app.trace_router import process_agent_trace


def test_process_agent_trace_empty_input():
    result = process_agent_trace([])
    assert "summary" in result
    assert "agent_type" in result
    assert isinstance(result["agent_type"], str)
    assert len(result["summary"]) > 0


def test_process_agent_trace_none_input():
    result = process_agent_trace(None)
    assert "summary" in result
    assert "agent_type" in result
    assert isinstance(result["agent_type"], str)
    assert len(result["summary"]) > 0


def test_process_agent_trace_single_string():
    result = process_agent_trace("Step 1: Single step execution")
    assert "summary" in result
    assert "agent_type" in result
    assert isinstance(result["agent_type"], str)
    assert len(result["summary"]) > 0
