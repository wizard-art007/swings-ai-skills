# Skill: tt-a1i-archify

Turn any idea, plan, or codebase into an interactive diagram or one-page answer: 10 diagram types, Architecture Diagnosis, Story video and PR walkthroughs. An Agent Skill for Claude Code, Codex, Cursor and more.

| | |
|---|---|
| Built from | https://github.com/tt-a1i/archify (commit 3dccf8168893) |
| Upstream licence | Apache-2.0 |
| Language upstream | JavaScript |
| Saved | 2026-11-26 |
| Security check | pass |
| Used by projects | 2 |

## Tools

### `archify_helper.py`
- `parse_text_lines(text) - Extract non-empty lines from description text, ignoring comments.`
- `text_to_mermaid(description, kind) - Convert text description into a Mermaid diagram source string.`
- `text_to_plantuml(description, kind) - Convert text description into a PlantUML diagram source string.`
- `generate_diagram(description, engine, kind) - Generate diagram source using requested engine ('mermaid' or 'plantuml').`
- `encode_kroki_url(diagram_source, diagram_type, output_format, kroki_base_url) - Encode diagram source into a GET-compatible Kroki URL.`
- `render_kroki(diagram_source, diagram_type, output_format, kroki_base_url, timeout) - Render diagram source using Kroki API via POST request.`

## Licence and source

Swings AI wrote the tools in `tt-a1i-archify/scripts/`. Files kept from upstream: `README_source.md`, `LICENSE`.
Tools derived from upstream code (credited under its licence): none.

Full record: `tt-a1i-archify/PROVENANCE.json`.
