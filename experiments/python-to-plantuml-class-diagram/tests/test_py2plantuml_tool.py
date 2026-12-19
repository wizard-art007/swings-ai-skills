import sys
import os

# Ensure src is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from py2plantuml_tool import (
    generate_class_diagram,
    generate_architecture_c4,
    generate_combined_diagram,
)


def test_generate_class_diagram_basic():
    sample_code = """
class Animal:
    def __init__(self, name):
        self.name = name
    def speak(self):
        pass
"""
    result = generate_class_diagram(sample_code, include_private=False)
    assert isinstance(result, str)
    assert "class Animal" in result or "Animal" in result


def test_generate_architecture_c4_basic():
    description = "System(system, 'A sample system', 'Does things')"
    result = generate_architecture_c4(description)
    assert isinstance(result, str)
    assert "system" in result


def test_generate_combined_diagram():
    sample_code = "class DummyClass:\n    pass\n"
    c4_desc = "Container(web, 'Web App', 'Python', 'Handles requests')"
    
    combined = generate_combined_diagram(sample_code, c4_desc, include_private=True)
    assert isinstance(combined, str)
    assert "@startuml" in combined
    assert "@enduml" in combined
    assert "DummyClass" in combined
    assert "web" in combined


def test_invalid_input_types():
    try:
        generate_class_diagram(123)
        assert False, "Expected TypeError"
    except TypeError:
        pass

    try:
        generate_architecture_c4(None)
        assert False, "Expected TypeError"
    except TypeError:
        pass
