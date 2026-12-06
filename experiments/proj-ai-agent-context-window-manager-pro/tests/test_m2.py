import sys
sys.path.insert(0, 'src')
from app.memory import compress_agent_history

def test_compress_agent_history():
    history = [
        "User asked to search database for active users.",
        "Agent executed query SELECT * FROM users WHERE active=1.",
        "Database returned 150 rows of user records.",
        "Agent formatted results into CSV format."
    ]
    summary_report = compress_agent_history(history, model="gpt-4")
    assert "summary" in summary_report
    assert "original_tokens" in summary_report
    assert "compressed_tokens" in summary_report
    assert summary_report["compressed_tokens"] <= summary_report["original_tokens"]
