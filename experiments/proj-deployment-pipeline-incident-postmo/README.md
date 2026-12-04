# Deployment Pipeline Incident Postmortem & Fix Generator

Parse deployment pipeline diffs and generate structured postmortem action items with automated Karate contract verification.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Parse pipeline diff: Parse deployment diff to identify modified deployment config files and failure vectors.
2. Generate postmortem actions: Generate structured JSON incident actions and test assertions from deployment failures.
3. Verify via Karate contract: Validate generated deployment health contracts using pattern matching.

## Skill tools used (copied into src/vendor/, with their licences)

- karatelabs-karate/karate_sim.py (sha256 a1854045d23ec3fe)
- the-pr-agent-pr-agent/pr_agent_sim.py (sha256 1946977e04b08d21)
