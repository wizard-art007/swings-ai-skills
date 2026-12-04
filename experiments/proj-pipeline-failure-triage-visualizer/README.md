# Pipeline Failure Triage & Visualizer

Automate the triage of deployment pipeline failures by parsing diffs, estimating token costs for AI analysis, and generating visual flowcharts of the failure path.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Failure Context Extraction: Parse a git diff to identify changed files and extract failure-relevant context.
2. AI Analysis Cost Estimator: Estimate the token budget required for an AI agent to analyze the failure context.
3. Failure Flow Visualization: Generate a Mermaid flowchart visualizing the pipeline steps leading to the failure.

## Skill tools used (copied into src/vendor/, with their licences)

- juliusbrussee-caveman/llm_token_budget_estimator.py (sha256 3af09232471d9182)
- mermaid-js-mermaid/mermaid_helper.py (sha256 be60475e21f1142d)
- the-pr-agent-pr-agent/pr_agent_sim.py (sha256 1946977e04b08d21)
