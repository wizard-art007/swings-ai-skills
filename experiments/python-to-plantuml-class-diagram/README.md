# Python-to-PlantUML Class Diagram & C4 Enhancer

An experimental software diagrams tool built under the Swings AI charter principles (offline-first, rigorous testing, small reversible steps).

## Idea
This project bridges Python source code analysis with structural architectural documentation. It takes raw Python source code, extracts class structures using vendor class diagram generation logic, and pairs it with C4 PlantUML structural descriptions to generate comprehensive modeling artifacts.

## Which Skill Tool It Uses and Why
- Uses `vendor.plantuml_plantuml.class_diagram_generator.parse_source` to inspect Python code strings and produce PlantUML class diagram syntax.
- Uses `vendor.plantuml_stdlib_c4_plantuml.c4_generator.generate_c4_puml` to structure high-level architectural contexts, satisfying our software diagrams / UML charter area while ensuring complete offline testability.

## How It Works
1. `src/py2plantuml_tool.py` exposes a clean wrapper `generate_combined_diagram(source_code, c4_description)`.
2. It invokes the vendor tools safely within standard library limits.
3. Fully unit tested offline via `pytest`.

## How to Run Tests
```bash
PYTHONPATH=src pytest tests/
```

## What Was Learned
Integrating external AST parsing and PlantUML text generation primitives into a unified pipeline allows rapid creation of developer tools without requiring external network access or heavy dependencies.
