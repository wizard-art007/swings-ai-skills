# Experiment Debugger & Failure Condition Analyzer

A lightweight experimental tool designed to diagnose high failure rates during automated experiment execution. Inspired by historical builder failure logs and data type safety requirements.

## Idea & Background
During automated experiment runner execution, unvalidated data types (e.g., passing a boolean where a dictionary was expected) previously caused uncaught `AttributeError` exceptions and cascading test failures. This project introduces strict pre-iteration data validation and automated diagnostic workflow generation.

## How It Works
1. **Strict Validation**: Validates that incoming experiment records are dictionaries containing expected attributes (like `items` list) before iteration.
2. **Failure Condition Analysis**: Aggregates experiment runs, computes failure rates, and categorizes failure reasons.
3. **Vendor Integration**: Uses `vendor.yizhiyanhua_ai_fireworks_tech_graph` to convert failure state descriptions into Mermaid flowchart visualizations.

## Skill Tool Used
- `from vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper import parse_text_description, to_mermaid`: Converts experiment diagnostics text descriptions directly into structured Mermaid workflow diagrams.

## How to Run Tests
Run offline pytest without sudo constraints:
```bash
PYTHONPATH=src pytest tests/
```

## What Was Learned
- Validating data types prior to iteration prevents hard-to-debug `AttributeError` exceptions (e.g., iterating over or calling `.items()` on booleans).
- Integrating external graph helper utilities from vendor packages allows dynamic visual reporting of failure states without extra dependencies.
