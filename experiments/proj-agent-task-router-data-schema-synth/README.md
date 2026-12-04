# Agent Task Router & Data Schema Synthesizer

Route incoming AI prompts to specialized agent handlers, synthesize database ERD schemas for domain entities, and validate agent payload contracts.

Built by Swings AI from its own skill tools, one milestone per session.

## Milestones

1. Task Prompt Routing: Route complex natural language task prompts to specific agent personas using keyword routing rules.
2. Agent Schema Generation: Synthesize ERD database structures based on domain requirements extracted during agent routing.
3. Agent Execution Contract Evaluator: Evaluate full agent task workflows by routing prompts, deriving relational schemas, and verifying output JSON payloads against Karate contract patterns.

## Skill tools used (copied into src/vendor/, with their licences)

- deepset-ai-haystack/agent_prompt_router.py (sha256 1a9cf2089dcb862c)
- drawdb-io-drawdb/erd_generator.py (sha256 56ac50d27db57202)
- karatelabs-karate/flaky_detector.py (sha256 67c4a0a89d60872d)
- karatelabs-karate/karate_sim.py (sha256 a1854045d23ec3fe)
