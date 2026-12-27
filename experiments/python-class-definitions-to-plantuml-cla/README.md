# Python-to-PlantUML Class Diagram Generator

An experimental developer tool that wraps `vendor.plantuml_plantuml.class_diagram_generator` to parse Python source code and generate clean PlantUML class diagrams.

## How It Works
- Uses the `parse_source` function from the vendor module `plantuml_plantuml`.
- Validates and wraps Python source code to handle AST/parsing expectations of the underlying utility.
- Exposes a clean, robust wrapper class `Py2PlantUMLTool` for converting Python code into PlantUML markup.

## Skill Tool Used
- `vendor.plantuml_plantuml.class_diagram_generator.parse_source`: Extracts classes, methods, and attributes from Python source code and formats them into PlantUML syntax.

## Running Tests
Run tests offline using pytest:
```bash
PYTHONPATH=src pytest tests/
```
