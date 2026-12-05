# Flaky Test Pattern Detector & C4 Diagram Generator

## Idea
An experimental project designed to close the **Flaky Test Pattern Detector** capability gap by combining test log analysis with automated PlantUML sequence diagram generation for flaky test debugging.

## How It Works
1. **Log Analysis**: Uses vendor skills (`karatelabs_karate` and `plantuml_plantuml`) to parse test execution logs, detect intermittent failures, and identify flaky patterns.
2. **Diagram Generation**: Converts the flakiness analysis into a PlantUML sequence diagram to visualize where and why test executions diverged.
3. **Validation**: Fully tested via pytest with strict offline test schemas (learning from past `KeyError` lessons by explicitly validating fixture keys and dictionary schemas).

## Vendor Skill Tools Used
- `vendor.karatelabs_karate.flaky_detector.detect_patterns`: Parses log files to extract patterns.
- `vendor.plantuml_plantuml.flake_hunter.detect_flaky_patterns`: Scans log records for intermittent failures.
- `vendor.plantuml_plantuml.flake_hunter.generate_flake_sequence`: Generates PlantUML visualization markup from analysis results.

## How to Run
```bash
pytest tests/
```

## What Was Learned
- Always inspect object schemas and test fixture keys before writing assertion logic (`KeyError` prevention).
- Combining raw log pattern recognition with sequence diagram generation makes flaky root-cause analysis significantly faster for developers.
