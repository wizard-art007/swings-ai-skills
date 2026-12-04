# Deployment Pipeline Workflow Diff & Process Mapper

Analyze pipeline configuration PR diffs to detect step changes and automatically generate BPMN 2.0 process workflow models for release deployment audits.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. diff_analysis: Parse deployment pipeline PR diffs and summarize modified, added, and removed steps.
2. bpmn_pipeline_mapping: Synthesize pipeline step sequences into BPMN 2.0 XML workflow diagrams.
3. deployment_audit_report: Combine pipeline diff parsing and BPMN model generation to create a complete deployment risk audit report.

## Skill tools used (copied into src/vendor/, with their licences)

- agents365-ai-drawio-skill/bpmn_generator.py (sha256 54a58aeb42e2bdd1)
- agents365-ai-drawio-skill/diagram_helper.py (sha256 29c4ff502e9c4e7f)
- the-pr-agent-pr-agent/pr_agent_sim.py (sha256 1946977e04b08d21)
