import pytest
from scripts.class_diagram_generator import parse_source

def test_parse_source_with_non_python_puml():
    # Simulate the failing Archimate input
    archimate_input = """@startuml
Motivation_Stakeholder(MS_01, "Stakeholder")
@enduml"""
    result = parse_source(archimate_input)
    # Ensure it doesn't crash and returns valid PlantUML
    assert "@startuml" in result
    assert result.strip().endswith("@enduml")

def test_parse_source_with_python_code():
    code = "class Test: pass"
    result = parse_source(code)
    assert "class Test" in result
    assert "@startuml" in result
