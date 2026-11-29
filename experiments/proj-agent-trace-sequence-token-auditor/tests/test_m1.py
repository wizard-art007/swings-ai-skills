import sys
sys.path.insert(0, 'src')
from app.trace_auditor import analyze_trace

def test_analyze_trace():
    messages = [
        {"role": "user", "content": "Analyze codebase for flaky tests."},
        {"role": "assistant", "content": "Found 2 potentially flaky test patterns in pipeline."}
    ]
    result = analyze_trace(messages, model="gpt-4")
    assert result["step_count"] == 2
    assert result["token_estimate"] > 0
    assert "summary" in result
