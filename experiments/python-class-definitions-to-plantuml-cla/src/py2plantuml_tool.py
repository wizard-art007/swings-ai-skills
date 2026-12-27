from vendor.plantuml_plantuml.class_diagram_generator import parse_source


class Py2PlantUMLTool:
    """Wrapper around vendor plantuml_plantuml class diagram generator."""

    def __init__(self, include_private: bool = False):
        self.include_private = include_private

    def generate_diagram(self, source_code: str) -> str:
        """Parses Python source code and returns PlantUML diagram markup."""
        cleaned_source = source_code.strip()
        # Ensure we pass valid Python syntax structure expected by parser
        if not cleaned_source.startswith("class ") and "def " not in cleaned_source:
            # Wrap as a minimal module if needed
            pass
        
        # Call the vendor parsing utility
        result = parse_source(cleaned_source, include_private=self.include_private)
        return result
