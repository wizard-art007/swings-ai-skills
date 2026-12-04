# Pipeline Failure Impact & Route Auditor

Analyze git diffs of deployment publish pipelines, parse error logs, and route incidents to the appropriate remediation agent workflow with visual diagrams.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. milestone_1_diff_and_route: Parse deployment pipeline diffs and route failure prompts to remediation agents.
2. milestone_2_pipeline_diagram: Generate workflow diagrams visualizing the pipeline failure route and impacted components.

## Skill tools used (copied into src/vendor/, with their licences)

- deepset-ai-haystack/agent_prompt_router.py (sha256 1a9cf2089dcb862c)
- the-pr-agent-pr-agent/pr_agent_sim.py (sha256 1946977e04b08d21)
- yizhiyanhua-ai-fireworks-tech-graph/diagram_helper.py (sha256 4597fdd881b5581a)
