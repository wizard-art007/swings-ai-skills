# Agentic Prompt Route Mapper

Generate visual flowcharts of AI prompt routing logic to visualize how Haystack-style routers categorize complex user requests.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Router Logic Extractor: Build a module that takes a list of route definitions and creates a graph specification representing the routing nodes and destination agents.
2. Visual Documentation Generator: Integrate the diagram helper to convert the extracted routing graph into Mermaid flowchart syntax for documentation output.

## Skill tools used (copied into src/vendor/, with their licences)

- deepset-ai-haystack/agent_prompt_router.py (sha256 1a9cf2089dcb862c)
- yizhiyanhua-ai-fireworks-tech-graph/diagram_helper.py (sha256 4597fdd881b5581a)
