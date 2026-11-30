# Flaky Test Pattern & Feature Contract Guard

Analyze test execution histories for flaky test patterns, cross-verify API contract diffs, and generate sequence diagram triage reports for unstable CI pipelines.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Flaky test pattern classification & feature parsing: Parse test execution logs and Karate DSL feature scenarios to calculate flake rates and categorize intermittent test failures.
2. Contract diff impact & assertion matching: Parse git code diffs and evaluate expected JSON schema patterns against actual payloads to pinpoint API contract drift in flaky steps.
3. Flaky sequence diagram & triage report generation: Synthesize detected flaky test patterns and API contract diffs into PlantUML sequence diagrams and actionable Markdown triage reports.

## Skill tools used (copied into src/vendor/, with their licences)

- karatelabs-karate/karate_sim.py (sha256 a1854045d23ec3fe)
- plantuml-plantuml/class_diagram_generator.py (sha256 9245c24bccd220a4)
- plantuml-plantuml/sequence_generator.py (sha256 0021aa8a195b04a7)
- the-pr-agent-pr-agent/pr_agent_sim.py (sha256 1946977e04b08d21)
