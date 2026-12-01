# Architecture Spec to Code Alignment Blueprint

Analyze high-level architecture specifications alongside Python source code to produce multi-engine diagrams and verify implementation alignment.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Architecture Diagram & Spec Parser: Parse architecture descriptions and generate multi-engine diagram representations using archify_helper.
2. Source Code Class Model Extractor: Extract class structures and PlantUML class diagrams from Python source code.
3. Architecture-to-Code Alignment & Blueprint Generator: Reconcile architecture components against code classes and generate a unified markdown blueprint report.

## Skill tools used (copied into src/vendor/, with their licences)

- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
- tt-a1i-archify/archify_helper.py (sha256 c77c8c152306fa7c)
