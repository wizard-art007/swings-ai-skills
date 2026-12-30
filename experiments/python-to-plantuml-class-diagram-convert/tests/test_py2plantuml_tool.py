import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from py2plantuml_tool import generate_plantuml_from_file


def test_generate_plantuml_valid_file(tmp_path):
    sample_py = tmp_path / "sample.py"
    sample_py.write_text(
        """
class SampleClass:
    def __init__(self, name: str):
        self.name = name

    def get_name(self) -> str:
        return self.name
""",
        encoding="utf-8",
    )

    result = generate_plantuml_from_file(str(sample_py))
    assert isinstance(result, str)
    assert "@startuml" in result
    assert "SampleClass" in result


def test_generate_plantuml_nonexistent_file():
    with pytest.raises(FileNotFoundError):
        generate_plantuml_from_file("nonexistent_file_12345.py")


def test_generate_plantuml_invalid_path_type():
    with pytest.raises(ValueError):
        generate_plantuml_from_file("")
