# Open Trace Viewer

Open Trace Viewer is a lightweight offline Python script designed to parse agent trace JSON logs, summarize agent execution steps, and automatically render Mermaid sequence diagrams for transparency and debugging.

## Features
- **Offline JSON Parsing**: Parses agent logs robustly whether structured as dict objects or raw lists.
- **Vendor Integration**:
  - Uses `affaan_m_ecc.agent_memory_summarizer` (`summarize_trace`) to generate human-readable step summaries.
  - Uses `tt_a1i_archify` (`text_to_mermaid`) to translate execution traces into structured Mermaid sequence diagrams.
- **Compact & Secure**: Written in standard library + requests only, fully tested offline.

## How to Run Tests
```bash
pytest
```

## What Was Learned
Integrating multi-vendor utility modules (`agent_memory_summarizer` and `archify_helper`) allows rapid composition of domain-specific developer tools (like agent trace visualization) with minimal custom code under 300 lines.
