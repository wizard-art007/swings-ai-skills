import sys
sys.path.insert(0, 'src')
from app.memory import compress_agent_history


def test_compress_agent_history_empty():
    report = compress_agent_history([])
    assert report["summary"] == ""
    assert report["original_tokens"] == 0
    assert report["compressed_tokens"] == 0


def test_compress_agent_history_none():
    report = compress_agent_history(None)
    assert report["summary"] == ""
    assert report["original_tokens"] == 0
    assert report["compressed_tokens"] == 0


def test_compress_agent_history_dicts():
    history = [
        {"action": "search", "query": "SELECT * FROM users"},
        {"action": "format", "result": "CSV"},
    ]
    report = compress_agent_history(history, model="gpt-4")
    assert "summary" in report
    assert report["compressed_tokens"] <= report["original_tokens"]
