#!/usr/bin/env python3
"""Parse Python class definitions using AST and convert them into PlantUML class diagram syntax."""

import ast
import sys
from typing import List, Optional, Tuple

def _format_ast_node(node: Optional[ast.AST]) -> str:
    if node is None: return ""
    if hasattr(ast, "unparse"):
        try: return ast.unparse(node)
        except Exception: pass
    if isinstance(node, ast.Name): return node.id
    if isinstance(node, ast.Constant): return repr(node.value)
    if isinstance(node, ast.Attribute): return f"{_format_ast_node(node.value)}.{node.attr}"
    return ""

def _get_visibility(name: str) -> str:
    if name.startswith("__") and not name.endswith("__"): return "-"
    if name.startswith("_") and not name.startswith("__"): return "#"
    return "+"

def _is_decorator_named(decorator_node: ast.AST, name: str) -> bool:
    if isinstance(decorator_node, ast.Name) and decorator_node.id == name: return True
    if isinstance(decorator_node, ast.Attribute) and decorator_node.attr == name: return True
    if isinstance(decorator_node, ast.Call): return _is_decorator_named(decorator_node.func, name)
    return False

class ClassDiagramGenerator:
    def __init__(self, include_private: bool = True):
        self.include_private = include_private

    def _should_include(self, name: str) -> bool:
        if not self.include_private and name.startswith("__") and not name.endswith("__"):
            return False
        return True

    def generate(self, source_code: str) -> str:
        try:
            tree = ast.parse(source_code)
        except SyntaxError:
            return "@startuml\n' Non-Python file or invalid syntax detected\n@enduml"

        lines = ["@startuml"]
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                lines.append(f"class {node.name} {{")
                lines.append("}")
        lines.append("@enduml")
        return "\n".join(lines)

def parse_source(source_code: str, include_private: bool = True) -> str:
    """Entry point for parsing source code into PlantUML.

    Args:
        source_code: Python source to parse.
        include_private: When False, dunder-style private members are excluded
            from the generated diagram. Defaults to True to preserve prior behaviour.
    """
    generator = ClassDiagramGenerator(include_private=include_private)
    return generator.generate(source_code)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as fh:
            print(parse_source(fh.read()))
    else:
        print(parse_source(sys.stdin.read()))
