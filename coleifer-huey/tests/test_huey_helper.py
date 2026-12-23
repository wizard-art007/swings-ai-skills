import sys
from unittest.mock import MagicMock, patch
import pytest

sys.path.insert(0, "scripts")

from huey_helper import generate_diagram_source, parse_description, render_diagram


def test_parse_description_defaults():
    parsed = parse_description("Simple task queue")
    assert parsed["broker"] == "RedisHuey (Redis)"
    assert parsed["worker_type"] == "Consumer (Multi-process)"
    assert parsed["tasks"] == ["Standard Task"]


def test_parse_description_custom_broker_and_tasks():
    parsed = parse_description("Postgres huey queue with periodic crontab task and flaky retry task using greenlets")
    assert parsed["broker"] == "PostgresHuey (PostgreSQL)"
    assert parsed["worker_type"] == "Consumer (Greenlet)"
    assert "Periodic Task (Crontab)" in parsed["tasks"]
    assert "Retryable Task" in parsed["tasks"]


def test_generate_mermaid_syntax():
    source = generate_diagram_source("Sqlite queue with threaded workers and pipeline chain tasks", "mermaid")
    assert source.startswith("graph TD")
    assert 'Broker["SqliteHuey (SQLite)"]' in source
    assert 'Consumer["Huey Consumer (Threaded)"]' in source
    assert "Task Pipeline / Chain" in source
    assert "Result Storage" in source


def test_generate_plantuml_syntax():
    source = generate_diagram_source("Memory huey setup with retryable task", "plantuml")
    assert source.startswith("@startuml")
    assert source.endswith("@enduml")
    assert "MemoryHuey (In-Memory)" in source
    assert "Retryable Task" in source


def test_generate_unsupported_diagram_type():
    with pytest.raises(ValueError) as exc_info:
        generate_diagram_source("Standard task", diagram_type="graphviz")
    assert "Unsupported diagram type" in str(exc_info.value)


@patch("requests.post")
def test_render_diagram_kroki(mock_post):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.content = b"<svg>Mocked SVG content</svg>"
    mock_post.return_value = mock_response

    diagram_source = "graph TD\n    A --> B"
    result = render_diagram(diagram_source, diagram_type="mermaid", output_format="svg")

    assert result == b"<svg>Mocked SVG content</svg>"
    mock_post.assert_called_once_with(
        "https://kroki.io/mermaid/svg",
        data=diagram_source.encode("utf-8"),
        headers={"Content-Type": "text/plain; charset=utf-8"},
        timeout=10,
    )
