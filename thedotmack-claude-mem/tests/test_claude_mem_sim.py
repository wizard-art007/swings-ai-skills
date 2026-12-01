import sys
import pytest

sys.path.insert(0, 'scripts')

from claude_mem_sim import ClaudeMem, Observation, MemoryEntry


def test_record_observation():
    mem = ClaudeMem()
    obs = mem.record_observation("session_1", "tool_call", "Ran pytest on auth module")
    assert obs.session_id == "session_1"
    assert obs.action_type == "tool_call"
    assert obs.details == "Ran pytest on auth module"
    assert len(mem.observations["session_1"]) == 1


def test_compress_session_with_fake_llm():
    mem = ClaudeMem()
    mem.record_observation("session_1", "file_edit", "Fixed auth token validation bug in auth.py")
    mem.record_observation("session_1", "decision", "Used JWT standard header")

    def fake_llm(prompt: str) -> str:
        assert "Fixed auth token validation bug" in prompt
        return (
            "Summary: Fixed auth token bug using standard JWT headers\n"
            "Tags: auth, jwt, security\n"
            "Takeaways:\n"
            "- Always check Bearer prefix\n"
            "- Use JWT header validation"
        )

    entry = mem.compress_session("session_1", llm_fn=fake_llm)
    assert entry.session_id == "session_1"
    assert "JWT headers" in entry.summary
    assert "auth" in entry.tags
    assert "jwt" in entry.tags
    assert len(entry.key_takeaways) == 2
    assert "Always check Bearer prefix" in entry.key_takeaways[0]


def test_compress_session_fallback():
    mem = ClaudeMem()
    mem.record_observation("sess_fallback", "error", "Database connection timeout in DB pool")
    entry = mem.compress_session("sess_fallback")
    assert entry.session_id == "sess_fallback"
    assert "Database connection timeout" in entry.key_takeaways[0]


def test_compress_nonexistent_session():
    mem = ClaudeMem()
    with pytest.raises(ValueError, match="No observations found"):
        mem.compress_session("non_existent_session")


def test_search_and_inject_context():
    mem = ClaudeMem()
    mem.record_observation("s1", "decision", "Refactored database pooling mechanism")

    def fake_llm(prompt: str) -> str:
        return (
            "Summary: Database pooling refactoring completed\n"
            "Tags: database, pool, performance\n"
            "Takeaways:\n"
            "- Max connections set to 20"
        )

    mem.compress_session("s1", llm_fn=fake_llm)

    results = mem.search_memory("database pool performance")
    assert len(results) > 0
    top_mem, score = results[0]
    assert top_mem.session_id == "s1"
    assert score > 0

    prompt_context = mem.inject_context("How do we handle database pool connections?")
    assert "[PERSISTENT MEMORY CONTEXT]" in prompt_context
    assert "Database pooling refactoring completed" in prompt_context
    assert "User Prompt: How do we handle database pool connections?" in prompt_context


def test_inject_context_no_match():
    mem = ClaudeMem()
    context = mem.inject_context("Unrelated topic about graphics rendering")
    assert context == "User Prompt: Unrelated topic about graphics rendering"


def test_json_serialization():
    mem = ClaudeMem()
    mem.record_observation("s1", "decision", "Selected SQLite for local memory")
    mem.compress_session("s1")

    json_data = mem.to_json()
    new_mem = ClaudeMem()
    new_mem.from_json(json_data)

    assert len(new_mem.memories) == 1
    assert new_mem.memories[0].session_id == "s1"
    assert "Selected SQLite for local memory" in new_mem.memories[0].key_takeaways[0]
