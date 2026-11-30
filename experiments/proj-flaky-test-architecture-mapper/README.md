# Flaky Test Architecture Mapper

Combine test coverage analysis with sequence diagram generation to visualize the execution flow of flaky tests and identify coverage gaps in their critical paths.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Flaky Pattern Extraction: Implement a function that analyzes test code snippets to identify potential flaky patterns (e.g., sleep calls, network dependencies) and returns a structured report.
2. Coverage Delta Integration: Integrate the coverage analyzer to calculate the coverage delta between a stable version and a flaky version of a test, highlighting lines that are inconsistently covered.
3. Sequence Diagram Generation: Generate a PlantUML sequence diagram from the flaky test analysis, showing the actors (Test, System, External) and the messages that represent the flaky interactions.
4. Unified Flaky Test Report: Combine flakiness analysis, coverage delta, and sequence diagram generation into a single report function that outputs a JSON-serializable dictionary containing all insights.

## Skill tools used (copied into src/vendor/, with their licences)

- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
- sebastianbergmann-php-code-coverage/test_coverage_analyzer.py (sha256 6e52a46c4b8bedde)
