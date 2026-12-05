# Skill: yizhiyanhua-ai-fireworks-tech-graph

Generate production-quality SVG+PNG technical diagrams from natural language. 7 styles, UML support, and AI/Agent workflow patterns.

| | |
|---|---|
| Built from | https://github.com/yizhiyanhua-ai/fireworks-tech-graph (commit 8a6972ba3695) |
| Upstream licence | MIT |
| Language upstream | Python |
| Saved | 2026-11-26 |
| Security check | pass |
| Used by projects | 4 |

## Tools

### `diagram_helper.py`
- `parse_text_description(text) - Parse a concise natural-language or arrow-based description into nodes and edges.`
- `build_pattern_spec(pattern, params) - Generate graph specifications for agent/AI workflow patterns.`
- `to_mermaid(graph_spec, style, direction) - Generate Mermaid flowchart markup with applied theme styling.`
- `to_plantuml(graph_spec, style) - Generate PlantUML component/flow markup with styled skinparam settings.`
- `encode_kroki_payload(source) - Encode diagram text using Kroki's URL-safe deflate + base64 algorithm.`
- `get_kroki_url(source, diagram_type, output_format, base_url) - Get the GET URL for a rendered diagram from Kroki.`
- `render_kroki(source, diagram_type, output_format, base_url, timeout, session) - Render a diagram via Kroki POST API endpoint.`
- `generate_diagram(description, pattern, diagram_type, style, direction) - High-level entry point to convert a description or agent workflow pattern`

## Licence and source

Swings AI wrote the tools in `yizhiyanhua-ai-fireworks-tech-graph/scripts/`. Files kept from upstream: `README_source.md`, `LICENSE`.
Tools derived from upstream code (credited under its licence): none.

Full record: `yizhiyanhua-ai-fireworks-tech-graph/PROVENANCE.json`.
