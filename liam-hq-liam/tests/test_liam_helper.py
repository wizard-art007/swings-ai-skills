import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, "scripts")

from liam_helper import (
    generate_diagram_source,
    parse_description_to_erd,
    render_diagram_kroki,
)


def test_parse_description_to_erd_tables():
    desc = "USERS (id int, name string)\nPOSTS (id int, title string, user_id int)"
    erd_data = parse_description_to_erd(desc)

    assert "USERS" in erd_data["entities"]
    assert "POSTS" in erd_data["entities"]

    users_cols = erd_data["entities"]["USERS"]
    assert len(users_cols) == 2
    assert users_cols[0] == ("int", "id", "PK")
    assert users_cols[1] == ("string", "name", "")

    posts_cols = erd_data["entities"]["POSTS"]
    assert len(posts_cols) == 3
    assert posts_cols[2] == ("int", "user_id", "FK")


def test_parse_description_to_erd_relationships():
    desc = "USERS has many POSTS"
    erd_data = parse_description_to_erd(desc)

    assert len(erd_data["relationships"]) == 1
    rel = erd_data["relationships"][0]
    assert rel[0] == "USERS"
    assert rel[2] == "POSTS"


def test_generate_mermaid_diagram():
    desc = "USERS (id int, name string)\nPOSTS (id int, user_id int)\nUSERS has many POSTS"
    mermaid_code = generate_diagram_source(desc, diagram_type="mermaid")

    assert mermaid_code.startswith("erDiagram")
    assert 'USERS ||--o{ POSTS : "has"' in mermaid_code
    assert "USERS {" in mermaid_code
    assert "int id PK" in mermaid_code
    assert "string name" in mermaid_code


def test_generate_plantuml_diagram():
    desc = "USERS (id int, name string)\nPOSTS (id int, user_id int)\nUSERS has many POSTS"
    plantuml_code = generate_diagram_source(desc, diagram_type="plantuml")

    assert "@startuml" in plantuml_code
    assert "@enduml" in plantuml_code
    assert "entity USERS {" in plantuml_code
    assert "* id : int" in plantuml_code
    assert "USERS -- POSTS : has" in plantuml_code


@patch("requests.post")
def test_render_diagram_kroki_mocked(mock_post):
    mock_response = MagicMock()
    mock_response.content = b"<svg>Mocked SVG Output</svg>"
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    source = "erDiagram\n    USERS {\n        int id PK\n    }"
    result = render_diagram_kroki(source, diagram_type="mermaid", output_format="svg")

    assert result == b"<svg>Mocked SVG Output</svg>"
    mock_post.assert_called_once_with(
        "https://kroki.io/mermaid/svg",
        json={"diagram_source": source},
        timeout=10,
    )
