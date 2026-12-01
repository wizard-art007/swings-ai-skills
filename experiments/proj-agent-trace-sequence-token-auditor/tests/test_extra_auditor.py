import sys
sys.path.insert(0, 'src')
from app.trace_auditor import analyze_trace


def test_analyze_trace_empty():
    result = analyze_trace([])
    assert result["step_count"] == 0
    assert result["token_estimate"] == 0
    assert "summary" in result


def test_analyze_trace_custom_model():
    messages = [
        {"role": "user", "content": "Run tests"},
        {"role": "assistant", "content": "All tests passed"}
    ]
    result = analyze_trace(messages, model="gpt-3.5-turbo")
    assert result["step_count"] == 2
    assert result["token_estimate"] > 0
    assert isinstance(result["summary"], str)
