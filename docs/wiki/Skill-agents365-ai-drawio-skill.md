# Skill: agents365-ai-drawio-skill

Agent skill that turns natural language, code, Terraform/K8s, SQL, OpenAPI, AsyncAPI, Protobuf and GraphQL sources into editable, tested draw.io architecture diagrams: incremental sync, multi-view projection, drift diff, CI architecture tests, whiteboard derasterize, interactive HTML/PPTX/Mermaid exports.

| | |
|---|---|
| Built from | https://github.com/Agents365-ai/drawio-skill (commit 9cc31843b5b7) |
| Upstream licence | MIT |
| Language upstream | Python |
| Saved | 2026-11-26 |
| Security check | pass |
| Used by projects | 5 |

## Tools

### `bpmn_generator.py`
- `generate_bpmn(process_description) - Generates a valid BPMN 2.0 XML string from a simple step-by-step process description.`

### `diagram_helper.py`
- `sanitize_id(raw_id) - Sanitize identifier for diagram nodes.`
- `parse_connection_line(line) - Parse a line representing a connection between two nodes.`
- `text_to_mermaid(text, diagram_style) - Convert simple text descriptions into Mermaid diagram source.`
- `text_to_plantuml(text, diagram_style) - Convert simple text descriptions into PlantUML diagram source.`
- `text_to_diagram(text, diagram_type, style) - Generate diagram code based on diagram type and style.`
- `encode_kroki_payload(diagram_source) - Encode diagram source using Deflate + URL-safe Base64 for Kroki GET requests.`
- `build_kroki_url(diagram_source, diagram_type, output_format, base_url) - Construct Kroki GET URL with compressed diagram payload.`
- `render_diagram(diagram_source, diagram_type, output_format, kroki_url, timeout, session) - Render diagram source using Kroki HTTP POST API.`

## Licence and source

Swings AI wrote the tools in `agents365-ai-drawio-skill/scripts/`. Files kept from upstream: `README_source.md`, `LICENSE`.
Tools derived from upstream code (credited under its licence): none.

Full record: `agents365-ai-drawio-skill/PROVENANCE.json`.
