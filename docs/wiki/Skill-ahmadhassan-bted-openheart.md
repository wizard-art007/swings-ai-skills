# Skill: ahmadhassan-bted-openheart

Succinct Compositional Program Graph (SCPG) static analysis engine & 14-diagram UML generator in Rust.

| | |
|---|---|
| Built from | https://github.com/AhmadHassan-BTed/OpenHeart (commit 69b77714694e) |
| Upstream licence | MIT |
| Language upstream | Rust |
| Saved | 2026-11-26 |
| Security check | pass |
| Used by projects | 1 |

## Tools

### `openheart_helper.py`
- `text_to_diagram(description, diagram_type) - Converts a short text description into a Mermaid diagram source string`
- `encode_mermaid_for_kroki(mermaid_code) - Encodes mermaid diagram source code for Kroki API using deflate and base64.`
- `get_kroki_url(mermaid_code, format_type, server_url) - Generates the Kroki URL for rendering a Mermaid diagram.`
- `render_diagram_remotely(mermaid_code, server_url, timeout) - Sends the mermaid code to the Kroki API and returns the rendered content (e.g. SVG).`

## Licence and source

Swings AI wrote the tools in `ahmadhassan-bted-openheart/scripts/`. Files kept from upstream: `README_source.md`, `LICENSE`.
Tools derived from upstream code (credited under its licence): none.

Full record: `ahmadhassan-bted-openheart/PROVENANCE.json`.
