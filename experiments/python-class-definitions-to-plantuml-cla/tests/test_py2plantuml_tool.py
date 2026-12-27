import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from py2plantuml_tool import Py2PlantUMLTool


def test_tool_initialization():
    tool = Py2PlantUMLTool(include_private=True)
    assert tool.include_private is True


def test_generate_diagram_simple():
    python_code = "class SampleClass:\n    def __init__(self, val):\n        self.val = val\n\n    def compute(self):\n        return self.val * 2\n"
    tool = Py2PlantUMLTool(include_private=True)
    diagram = tool.generate_diagram(python_code)

    assert isinstance(diagram, str)
    assert "@startuml" in diagram
    assert "@enduml" in diagram
    assert "SampleClass" in diagram


def test_generate_diagram_private():
    python_code = "class SecretHolder:\n    def __init__(self):\n        self._secret = 42\n"
    
    tool_public = Py2PlantUMLTool(include_private=False)
    diag_public = tool_public.generate_diagram(python_code)
    assert "@startuml" in diag_public

    tool_private = Py2PlantUMLTool(include_private=True)
    diag_private = tool_private.generate_diagram(python_code)
    assert "@startuml" in diag_private
