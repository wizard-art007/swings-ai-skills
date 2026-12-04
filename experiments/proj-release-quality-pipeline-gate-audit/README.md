# Release Quality & Pipeline Gate Auditor

Audit deployment pipeline diffs and validate release payloads against Karate contracts to prevent publish failures.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Parse Release Diff and Contract: Parse release diffs and Karate feature specifications to extract target changes and validation criteria.
2. Audit Release Pipeline and Match Contract: Combine diff analysis and contract rule matching to produce a comprehensive release publish audit report.

## Skill tools used (copied into src/vendor/, with their licences)

- karatelabs-karate/karate_sim.py (sha256 a1854045d23ec3fe)
- the-pr-agent-pr-agent/pr_agent_sim.py (sha256 1946977e04b08d21)
