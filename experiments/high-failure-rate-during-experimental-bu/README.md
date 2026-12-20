# Sandbox Diagnostics & Pre-flight Checks

A small experimental project designed to reduce build failures by implementing rigorous pre-flight checks and visual diagnostic reporting for sandbox environments.

## Idea & Motivation
High failure rates during experimental builds often stem from unmet file system permissions or unexpected environment constraints. This project runs pre-flight diagnostics before any execution, catching issues early and preventing false-positive test failures.

## Skill Tool Integration
This project imports and uses the vendor skill tool `yizhiyanhua_ai_fireworks_tech_graph.diagram_helper` to convert pre-flight check outcomes and failure pathways into visual Mermaid flowchart markup for diagnostic reporting.

## How to Run
```bash
pytest tests/
```

## What Was Learned
- Aligning test assertions with restricted file system permissions prevents flaky pre-flight check failures.
- Integrating diagram helper tools directly into diagnostic reporting bridges the gap between raw check logs and visual troubleshooting.
