# Milestone & Experiment Build Error Analyzer

An experimental tool designed to analyze root causes of build errors in AI agent experiments and milestones, leveraging vendor utility functions for flakiness detection and diagram generation.

## Idea
High failure rates during experimental milestone builds need automated diagnostics. This tool parses build logs, detects failure and flakiness patterns, and produces PlantUML sequence diagrams for visualization.

## Skill Tool Used
- `from vendor.plantuml_plantuml.flake_hunter import detect_flakiness, detect_flaky_patterns, generate_flake_sequence`
  - *Why*: It provides robust log parsing and visualization helpers for test stability and build error investigations.

## How to Run Tests
```bash
pytest tests/
```

## What Was Learned
- Vendor modules expect specific return structures (e.g., dictionaries for flake analysis), requiring careful adapter methods around simulation results.
- Automated error sequence diagrams help pinpoint repeating experimental failure patterns quickly.
