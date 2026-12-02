"""Source Code Class Model Extractor milestone implementation."""

import ast
from typing import Dict, Any, List
from vendor.plantuml_plantuml.class_diagram_generator import parse_source


def extract_code_model(source_code: str, include_private: bool = False) -> Dict[str, Any]:
    """Extract class structures and PlantUML class diagrams from Python source code.

    Args:
        source_code: Raw Python source code string.
        include_private: Whether to include private members in the generation.

    Returns:
        A dictionary containing 'plantuml' (str) and 'classes' (list of str).
    """
    # Use vendor skill to parse source and produce PlantUML class diagram string
    plantuml_result = parse_source(source_code, include_private=include_private)

    # Extract class names using Python's ast module to validate against interface expectations
    classes: List[str] = []
    try:
        tree = ast.parse(source_code)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                if node.name not in classes:
                    classes.append(node.name)
    except SyntaxError:
        pass

    return {
        'plantuml': plantuml_result,
        'classes': classes
    }
