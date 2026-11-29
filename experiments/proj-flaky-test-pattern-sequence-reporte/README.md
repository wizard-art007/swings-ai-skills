# Flaky Test Pattern & Sequence Reporter

Detect flaky test execution patterns in test history and combine coverage delta analysis with sequence diagrams to pinpoint volatile test flows.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Flaky Pattern Detector: Analyze test run histories to identify flaky test patterns such as retry passes and inconsistent commit outcomes.
2. Flaky Coverage Impact Assessment: Integrate code coverage delta analysis to assess risk levels associated with detected flaky test patterns.
3. Flaky Execution Sequence Diagram Generator: Generate PlantUML sequence diagrams illustrating the execution and retry steps of flaky test suites.

## Skill tools used (copied into src/vendor/, with their licences)

- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
- sebastianbergmann-php-code-coverage/test_coverage_analyzer.py (sha256 6e52a46c4b8bedde)
