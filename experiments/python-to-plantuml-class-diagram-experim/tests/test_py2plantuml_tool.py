import sys
from pathlib import Path

# Ensure src is in path and offline execution
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from py2plantuml_tool import PythonToPlantUMLConverter
from vendor.activiti_activiti.activiti_helper import sanitize_id


def test_sanitize_id():
    """Verify vendor activiti helper integration works correctly."""
    assert sanitize_id("MyClass_Name") == "MyClass_Name"
    assert sanitize_id("class-name with spaces") == "class_name_with_spaces"


def test_converter_basic():
    """Test generating PlantUML from simple Python class definitions."""
    code = """
class SampleService:
    def __init__(self, name):
        self.name = name
    
    def process(self):
        pass
"""
    converter = PythonToPlantUMLConverter(include_private=False)
    result = converter.convert_code(code)
    
    assert isinstance(result, str)
    assert len(result) > 0


def test_converter_syntax_error_resilience():
    """Ensure converter handles invalid syntax gracefully."""
    bad_code = "class broken syntax here"
    converter = PythonToPlantUMLConverter()
    result = converter.convert_code(bad_code)
    assert isinstance(result, str)
