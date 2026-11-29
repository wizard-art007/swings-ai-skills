# AffrescoUI Native AI-reprogrammable App Simulator

## Idea & Overview
Inspired by rising interest in native AI-reprogrammable application architectures (such as `RiccardoSottini/AffrescoUI`), this experimental offline simulator demonstrates a self-reprogrammable UI architecture. The simulator takes high-level natural language intent prompts, routes them using an integrated AI vendor skill tool (`deepset_ai_haystack`), recompiles virtual UI component states, and uses architectural diagram utilities (`agents365_ai_drawio_skill`) to output visual representations of the reconfigured component topology.

## How It Works
1. **Intent Routing**: The core engine uses `vendor.deepset_ai_haystack.agent_prompt_router.route_prompt` to analyze user modification requests and classify them into appropriate UI component modification intents.
2. **State Simulation**: The simulator maintains an offline virtual component tree and updates layout states or properties dynamically.
3. **Diagrammatic Export**: Using `vendor.agents365_ai_drawio_skill.diagram_helper.text_to_mermaid`, the active component topology is automatically exported as a live Mermaid diagram specification.

## Vendor Skills Utilized
- `vendor.deepset_ai_haystack.agent_prompt_router`: Provides semantic intent routing for prompt-driven UI reconfigurations.
- `vendor.agents365_ai_drawio_skill.diagram_helper`: Converts component state descriptions and topology graphs into standardized diagram formats.

## How to Run
```bash
# Run tests offline
pytest tests/
```

## What Was Learned
- Combining prompt routing engines with diagram generation bridges the gap between dynamic agentic state changes and observable architectural validation.
- Offline simulators allow safe, sandboxed experimentation with self-modifying UI paradigms without risking production environments.
