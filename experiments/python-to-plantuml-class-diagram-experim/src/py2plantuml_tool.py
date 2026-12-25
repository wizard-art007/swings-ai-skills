import ast
import sys
from pathlib import Path

# Import vendor modules as required by Swings AI charter
sys.path.insert(0, str(Path(__file__).parent))
from vendor.plantuml_plantuml.class_diagram_generator import parse_source
from vendor.activiti_activiti.activiti_helper import sanitize_id, format_mermaid_node


class PythonToPlantUMLConverter:
    """Converts Python source code into PlantUML class diagrams using vendor tools."""

    def __init__(self, include_private: bool = False):
        self.include_private = include_private

    def convert_code(self, source_code: str) -> str:
        """Parses Python source code and generates PlantUML class diagram representation.

        Leverages vendor.plantuml_plantuml and sanitizes identifiers using activiti_helper.
      
        """
        # Utilize vendor parser
        base_puml = parse_source(source_code, include_private=self.include_private)
        
        # Parse AST locally to augment with sanitized node information
        try:
            tree = ast.parse(source_code)
        except SyntaxError:
            return base_puml

        classes = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                safe_name = sanitize_id(node.name)
                classes.append(safe_name)

        # Enhance PlantUML output with metadata comments or structured framing
        header = "@startuml\nskinparam classAttributeIconSize 0\n"
        footer = "\n@enduml"
        
        # If base_puml is empty or minimal, build standard representation
        if not base_puml.strip():
            lines = [header]
            for cls in classes:
                lines.append(f"class {cls} {{")
                lines.append("}")
            lines.append(footer)
            return "\n".join(lines)

        return base_puml
