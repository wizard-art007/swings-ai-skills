# Cohere Transcribe 2 Speech Recognition Client

A lightweight experimental wrapper for offline speech-to-text intent routing.

## How it works
The project simulates a local speech-to-text pipeline that processes audio bytes, converts them to text, and uses the `deepset_ai_haystack.agent_prompt_router` skill to categorize the user's intent. 

## Skill Tools Used
- `deepset_ai_haystack.agent_prompt_router`: Used to route transcription text to specific AI agents (e.g., 'coding'), enabling downstream automation.
- `plantuml_plantuml.class_diagram_generator`: Included to allow the pipeline to generate visual documentation based on routed commands.

## Running Tests
Run tests from the root directory using pytest:
```bash
pytest tests/test_transcribe_client.py
```

## Learnings
1. Intent routing is the critical bridge between raw audio and agentic execution.
2. Rigid schema validation in tests prevents integration mismatches when chaining agent tools.
3. Offline-first architectural patterns benefit from modular, schema-based routing (Haystack approach).
