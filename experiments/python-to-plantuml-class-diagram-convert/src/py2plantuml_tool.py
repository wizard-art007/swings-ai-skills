import os
from vendor.plantuml_plantuml.class_diagram_generator import parse_source


def generate_plantuml_from_file(file_path: str, include_private: bool = False) -> str:
    """Read a Python source file with explicit validation and generate a PlantUML class diagram.

    Args:
        file_path: Path to the Python source file.
        include_private: Whether to include private members in the diagram.

    Returns:
        PlantUML class diagram string.
    """
    if not isinstance(file_path, str) or not file_path.strip():
        raise ValueError("Invalid file path provided.")

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Source file not found: {file_path}")

    if not os.path.isfile(file_path):
        raise ValueError(f"Path is not a valid file: {file_path}")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            source_code = f.read()
    except Exception as e:
        raise IOError(f"Failed to read file {file_path}: {e}")

    if not source_code.strip():
        return "@startuml\n@enduml"

    # Use vendor tool to parse source into PlantUML
    puml_result = parse_source(source_code, include_private=include_private)
    return puml_result
