import sys
import pytest
sys.path.insert(0, 'src')
from app.trace_router import process_agent_trace

def test_process_agent_trace():
    trace = [
        "Step 1: Agent sent prompt to check database status",
        "Step 2: Database query timed out intermittently",
        "Step 3: Agent retried query and received valid response"
    ]
    result = process_agent_trace(trace)
    assert "summary" in result
    assert "agent_type" in result
    assert isinstance(result["agent_type"], str)
    assert len(result["summary"]) > 0
