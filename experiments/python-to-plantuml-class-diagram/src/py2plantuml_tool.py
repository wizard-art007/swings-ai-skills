"""
Python-to-PlantUML Class Diagram & C4 Enhancer Tool
Imports and utilizes vendor parsing and generation capabilities offline.
"""

from vendor.plantuml_plantuml.class_diagram_generator import parse_source
from vendor.plantuml_stdlib_c4_plantuml.c4_generator import generate_c4_puml


def generate_class_diagram(source_code: str, include_private: bool = False) -> str:
    """Parse Python source code and return PlantUML class diagram string."""
    if not isinstance(source_code, str):
        raise TypeError("Source code must be a string")
    return parse_source(source_code, include_private=include_private)


def generate_architecture_c4(description: str) -> str:
    """Generate C4-PlantUML diagram from description."""
    if not isinstance(description, str):
        raise TypeError("Description must be a string")
    return generate_c4_puml(description)


def generate_combined_diagram(source_code: str, c4_description: str, include_private: bool = False) -> str:
    """Combine Python class diagram output and C4 architectural context."""
    class_puml = generate_class_diagram(source_code, include_private=include_private)
    c4_puml = generate_architecture_c4(c4_description)
    
    combined = (
        "@startuml\n"
        "' --- Python Class Structures ---\n"
        f"{class_puml}\n\n"
        "' --- C4 Architectural Context ---\n"
        f"{c4_puml}\n"
        "@enduml"
    )
    return combined
