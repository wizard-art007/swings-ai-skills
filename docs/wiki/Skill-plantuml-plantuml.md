# Skill: plantuml-plantuml

Generate diagrams from textual description

| | |
|---|---|
| Built from | https://github.com/plantuml/plantuml (commit 7b14a90cf897) |
| Upstream licence | LGPL-3.0 |
| Language upstream | Java |
| Saved | 2026-11-26 |
| Security check | pass |
| Used by projects | 16 |

## Tools

### `class_diagram_generator.py`
- `parse_source(source_code, include_private) - Parse raw Python source code and return PlantUML string.`
- `parse_file(file_path, include_private) - Parse a Python source file and return PlantUML string.`
- `main(argv) - CLI entry point for Python-to-PlantUML class diagram generator.`

### `flake_hunter.py`
- `detect_flakiness(results) - Detect whether test executions exhibit flakiness.`
- `detect_flaky_patterns(logs) - Parse input execution logs for intermittent test failure patterns.`
- `generate_flake_sequence(analysis, title) - Generate PlantUML sequence diagram for flaky tests.`

### `flaky_test_detector.py`
- `detect_flaky_patterns(history) - Analyze test run history to identify flaky test patterns.`
- `summarize(results) - Produce a compact summary of detection results.`

### `sequence_generator.py`
- `make_sequence(actors, messages, title, autonumber) - Generate PlantUML sequence-diagram text.`

## Licence and source

Swings AI wrote the tools in `plantuml-plantuml/scripts/`. Files kept from upstream: `README_source.md`, `LICENSE`, `patches/001-add-clear-javadoc-comments-to-every-publ.patch`.
Tools derived from upstream code (credited under its licence): none.

Full record: `plantuml-plantuml/PROVENANCE.json`.
