# Chess Openings Visualizer

An offline Python tool for simulating, analyzing, and visualizing chess openings. It translates PGN/move sequences and opening lines into structured architectural diagrams (Mermaid / PlantUML) using embedded vendor capabilities, while providing offline move validation and statistics.

## How It Works
- **Move Simulation & State**: Tracks board position state, move history, and basic opening classification.
- **Diagram Generation**: Integrates the vendor skill `tt_a1i_archify` to transform chess opening variation lines and architectural flows into clean Mermaid state/sequence diagrams.
- **Offline Analysis**: Performs move validation without external dependencies.

## Vendor Skill Used
- `vendor.tt_a1i_archify`: Specifically uses `text_to_mermaid` and `parse_text_lines` to turn opening move trees and variations into visual diagrams suitable for documentation and offline review.

## Running Tests
```bash
pytest tests/
```
