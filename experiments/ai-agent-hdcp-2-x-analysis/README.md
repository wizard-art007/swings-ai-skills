# AI Agent HDCP 2.x Analysis Simulator

An offline experimental simulator modeling HDCP 2.x cryptographic session exchanges, key verification steps, and agent-driven security analysis workflows.

## Idea & Background
Inspired by research concepts around hardware authentication, firmware key analysis, and cryptographic protocol state machines. This tool provides a deterministic offline simulation environment to trace handshake states and analyze protocol resilience.

## Vendor Skill Tools Used
This project integrates and exercises three vendor packages located in `src/vendor/`:
1. **`vendor.deepset_ai_haystack.agent_prompt_router`**: Routes diagnostic queries to the appropriate agent handlers based on keyword analysis.
2. **`vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper`**: Parses protocol states into graph representations and outputs Mermaid diagrams.
3. **`vendor.affaan_m_ecc.agent_memory_summarizer`**: Summarizes the execution trace logs generated during the simulation.

## How to Run
Run tests offline using pytest:
```bash
pytest tests/
```
