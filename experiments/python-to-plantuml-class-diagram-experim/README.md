# Python-to-PlantUML Class Diagram Experiment

A lightweight developer utility that combines AST-based Python source inspection with vendor skill modules (`vendor.plantuml_plantuml` and `vendor.activiti_activiti`) to generate robust PlantUML class diagrams and workflow descriptions, complete with offline unit testing.

## How It Works
1. **AST Inspection**: Parses Python source files or module ASTs to extract classes, methods, visibility attributes, and inheritance hierarchies.
2. **Vendor Skill Integration**:
   - Uses `vendor.plantuml_plantuml.class_diagram_generator.parse_source` to generate core class diagram structures.
   - Integrates `vendor.activiti_activiti.activiti_helper` to sanitize node IDs and format diagram elements following BPMN/diagram standards.
3. **Export**: Outputs clean PlantUML notation ready for visualization.

## Which Skill Tool Is Used and Why
- **`vendor.plantuml_plantuml.class_diagram_generator`**: Provides foundational parsing routines to convert Python code structures into PlantUML syntax.
- **`vendor.activiti_activiti.activiti_helper`**: Leveraged for ID sanitization and validation of diagram components, ensuring robust node naming and format compliance.

## How to Run
```bash
# Run unit tests offline
PYTHONPATH=src pytest tests/
```

## What Was Learned
- Running test suites without `sudo` constraints (avoiding `-E` environment preservation issues) ensures consistent and reliable test runner execution.
- Combining AST parsing with vendor utilities provides a clean bridge between Python introspection and declarative diagramming formats.
