# Python-to-PlantUML Class Diagram Converter

A robust, offline-capable experimental skill that converts Python source files or class definitions into PlantUML class diagrams. It leverages the built-in `vendor.plantuml_plantuml.class_diagram_generator` module and implements explicit file permission and input validation checks.

## How It Works
1. Validates input source file paths and permissions explicitly.
2. Reads Python source code safely without executing or importing the module (preventing arbitrary code execution).
3. Utilizes `vendor.plantuml_plantuml.class_diagram_generator.parse_source` to generate accurate PlantUML class diagrams.
4. Provides clean, tested outputs ready for visualization.

## Which Skill Tool Is Used and Why
- **`vendor.plantuml_plantuml.class_diagram_generator`**: Used because it provides direct parsing of Python source code into PlantUML class diagrams with fine-grained control over private member inclusion.

## How to Run
Run tests offline with pytest (without sudo constraints):
```bash
pytest tests/
```

## What Was Learned
- Always validate input file existence and readability explicitly before passing paths to parsing utilities.
- Avoid using `sudo` when running test suites to prevent environment configuration issues and test runner failures.
