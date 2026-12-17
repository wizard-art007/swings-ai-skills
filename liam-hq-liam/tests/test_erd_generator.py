import sys
import tempfile
from pathlib import Path

sys.path.insert(0, 'scripts')
from erd_generator import generate_erd, parse_schema, export_erd


def test_generate_erd_has_many():
    res = generate_erd("User has many Orders")
    assert isinstance(res, str)
    assert "erDiagram" in res
    assert "User" in res
    assert "Order" in res
    assert "||--o{" in res
    assert '"has many"' in res


def test_generate_erd_has_one():
    res = generate_erd("User has one Profile")
    assert "User" in res
    assert "Profile" in res
    assert "||--||" in res


def test_generate_erd_belongs_to():
    res = generate_erd("Order belongs to User")
    assert "User" in res
    assert "Order" in res
    assert "User ||--o{ Order" in res


def test_generate_erd_many_to_many():
    res = generate_erd("Student many to many Course")
    assert "Student" in res
    assert "Course" in res
    assert "}o--o{" in res


def test_generate_erd_sql_input():
    sql = """
    CREATE TABLE users (id INT PRIMARY KEY, name VARCHAR(100));
    CREATE TABLE orders (id INT PRIMARY KEY, user_id INT, FOREIGN KEY (user_id) REFERENCES users(id));
    """
    res = generate_erd(sql, output_format="mermaid")
    assert "erDiagram" in res
    assert "User" in res
    assert "Order" in res


def test_generate_erd_dbml_format():
    res = generate_erd("User has many Orders", output_format="dbml")
    assert "Table User {" in res
    assert "Table Order {" in res
    assert "Ref: User.id < Order.id" in res


def test_generate_erd_json_format():
    res = generate_erd("User has many Orders", output_format="json")
    assert '"entities": [' in res
    assert '"User"' in res
    assert '"Order"' in res


def test_parse_schema():
    schema_info = parse_schema("User has many Orders")
    assert "User" in schema_info["entities"]
    assert "Order" in schema_info["entities"]
    assert len(schema_info["relationships"]) == 1
    assert schema_info["relationships"][0]["from"] == "User"
    assert schema_info["relationships"][0]["to"] == "Order"


def test_export_erd_file():
    with tempfile.TemporaryDirectory() as tmpdir:
        out_file = Path(tmpdir) / "output.mmd"
        res = export_erd("User has many Orders", output_format="mermaid", file_path=str(out_file))
        assert out_file.exists()
        content = out_file.read_text(encoding="utf-8")
        assert content == res
        assert "User" in content


def test_empty_input():
    res = generate_erd("")
    assert res == "erDiagram"
