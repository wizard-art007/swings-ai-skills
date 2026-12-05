"""Extract class definitions and structural PlantUML diagrams from Python source code strings."""

import ast
import re
from typing import Any, Dict, List, Optional


def _strip_private_from_plantuml(plantuml: str) -> str:
    """Remove lines that represent private members (leading underscore) from PlantUML output.

    The vendor generator may include private members (e.g. ``#_internal()``) even when
    ``include_private`` is False, so we defensively filter them out here.
    """
    if not plantuml:
        return plantuml

    lines = plantuml.splitlines()
    filtered: List[str] = []
    for line in lines:
        stripped = line.strip()
        # Skip lines that declare a private member: starts with a visibility marker
        # (+, -, #, ~) followed by an identifier beginning with underscore, or a bare
        # identifier beginning with underscore.
        if re.match(r"^[+#~\-]?\s*_\w+", stripped):
            continue
        # Also skip attribute declarations like ``- _field: type`` or ``# _field``
        if re.match(r"^[+#~\-]?\s*_\w+\s*:", stripped):
            continue
        filtered.append(line)
    return "\n".join(filtered)


def _extract_classes_from_ast(tree: ast.AST) -> Dict[str, Dict[str, Any]]:
    """Walk the AST and collect class definitions with their public methods/attributes."""
    classes: Dict[str, Dict[str, Any]] = {}

    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue

        methods: List[str] = []
        attributes: List[str] = []

        for item in node.body:
            # Methods
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not item.name.startswith("_"):
                    methods.append(item.name)
            # Class-level attribute assignments (e.g. ``x = 1`` or ``x: int = 1``)
            elif isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name) and not target.id.startswith("_"):
                        attributes.append(target.id)
            elif isinstance(item, ast.AnnAssign):
                if isinstance(item.target, ast.Name) and not item.target.id.startswith("_"):
                    attributes.append(item.target.id)

        classes[node.name] = {
            "name": node.name,
            "methods": methods,
            "attributes": attributes,
        }

    return classes


def inspect_code_classes(source_code: str, include_private: bool = False) -> Dict[str, Any]:
    """Inspect Python source code and return class metadata plus a PlantUML class diagram.

    Args:
        source_code: Raw Python source code as a string.
        include_private: When True, private members (leading underscore) are retained
            in the generated PlantUML diagram. Defaults to False.

    Returns:
        A dict with keys:
            - ``class_count`` (int): number of top-level classes found.
            - ``classes`` (dict): mapping of class name -> {name, methods, attributes}.
            - ``plantuml`` (str): PlantUML class diagram source.
    """
    if not source_code or not source_code.strip():
        return {
            "class_count": 0,
            "classes": {},
            "plantuml": "@startuml\n@enduml\n",
        }

    # Parse the source into an AST.
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        # Gracefully handle syntax errors: return an empty result.
        return {
            "class_count": 0,
            "classes": {},
            "plantuml": "@startuml\n@enduml\n",
        }

    # Extract class metadata from the AST.
    classes = _extract_classes_from_ast(tree)

    # Generate the PlantUML diagram using the vendor skill tool.
    from vendor.plantuml_plantuml.class_diagram_generator import parse_source

    try:
        plantuml = parse_source(source_code, include_private=include_private)
    except Exception:
        # Fallback: build a minimal PlantUML diagram from the AST data.
        plantuml = _build_plantuml_from_classes(classes)

    # Defensively strip private members when not requested.
    if not include_private:
        plantuml = _strip_private_from_plantuml(plantuml)

    return {
        "class_count": len(classes),
        "classes": classes,
        "plantuml": plantuml,
    }


def _build_plantuml_from_classes(classes: Dict[str, Dict[str, Any]]) -> str:
    """Build a minimal PlantUML class diagram from extracted class metadata (fallback)."""
    if not classes:
        return "@startuml\n@enduml\n"

    lines: List[str] = ["@startuml"]
    for cls in classes.values():
        lines.append(f"class {cls['name']} {{")
        for attr in cls["attributes"]:
            lines.append(f"  + {attr}")
        for method in cls["methods"]:
            lines.append(f"  + {method}()")
        lines.append("}")
    lines.append("@enduml")
    return "\n".join(lines) + "\n"
