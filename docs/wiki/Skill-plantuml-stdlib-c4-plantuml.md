# Skill: plantuml-stdlib-c4-plantuml

C4-PlantUML combines the benefits of PlantUML and the C4 model for providing a simple way of describing and communicate software architectures

| | |
|---|---|
| Built from | https://github.com/plantuml-stdlib/C4-PlantUML (commit f998c46833da) |
| Upstream licence | MIT |
| Language upstream | PlantUML |
| Saved | 2026-11-26 |
| Security check | pass |
| Used by projects | 2 |

## Tools

### `c4_generator.py`
- `generate_c4_puml(description) - Turns a short text description into a C4-PlantUML diagram source string.`
- `render_via_kroki(puml_code, format_type) - Sends PlantUML source code to the public Kroki API and returns the rendered output url or`

### `c4_plantuml_generator.py`
- `text_to_spec(text) - Parse a textual description into a structured C4 architecture specification.`
- `generate_plantuml(input_data) - Generate C4-PlantUML diagram source code from text or structured specification.`
- `encode_kroki_url(plantuml_code, output_format, kroki_url) - Encode diagram source code into Kroki GET URL.`
- `render_kroki(plantuml_code, output_format, kroki_url, timeout) - Render PlantUML diagram via Kroki POST request.`
- `main()`

## Licence and source

Swings AI wrote the tools in `plantuml-stdlib-c4-plantuml/scripts/`. Files kept from upstream: `README_source.md`, `LICENSE`.
Tools derived from upstream code (credited under its licence): none.

Full record: `plantuml-stdlib-c4-plantuml/PROVENANCE.json`.
