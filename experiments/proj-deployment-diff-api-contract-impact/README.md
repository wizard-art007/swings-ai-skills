# Deployment Diff & API Contract Impact Analyzer

Parse Git diffs and Karate API feature specifications to evaluate deployment risks and generate UML sequence visualizers for changed endpoints.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Diff Parser & Karate Scenario Impact Assessor: Parse unified git diffs and evaluate modified endpoints against Karate BDD API feature files to identify impacted test scenarios.
2. Contract Pattern Matcher & Risk Scoring: Validate API response payloads against Karate fuzzy contract patterns and score deployment failure risks based on diff changes.
3. Impact Sequence Visualizer & Pipeline Report Generator: Generate PlantUML sequence diagrams depicting impacted API contract interactions and build a unified pipeline safety report.

## Skill tools used (copied into src/vendor/, with their licences)

- karatelabs-karate/karate_sim.py (sha256 a1854045d23ec3fe)
- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
- the-pr-agent-pr-agent/pr_agent_sim.py (sha256 1946977e04b08d21)
