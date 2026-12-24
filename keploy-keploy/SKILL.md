---
name: keploy-keploy
description: Open-source platform for creating safe, isolated production sandboxes for API, integration, and E2E testing.
source: https://github.com/keploy/keploy
license: Apache-2.0
stars: 20478
language: Go
topics: agentic-ai, ai-testing-tool, api-testing, code-quality, mock, mock-data-generator, mock-framework, test-automation, test-automation-framework, test-generation, testing, testing-library, testing-tool, testing-tools
saved: 2026-12-24
---

# keploy/keploy

## When to use
Use this skill when the task involves:
- Generating automated API, integration, and E2E tests from real user traffic or traffic flows.
- Creating code-less mocks and stubs for HTTP calls, databases (Postgres, MySQL, MongoDB), and message queues (Kafka, RabbitMQ).
- Setting up isolated production-like sandboxes for testing distributed systems or microservices.
- Improving test coverage quickly without modifying application source code (leveraging eBPF network-layer capture).
- Executing test-generation, test-automation, or running simulation scripts via `keploy_sim.py`.

## How to use
- **Source Code**: Cloned on demand via `ensure_repo(skill)`. Refer to `README_source.md` for upstream details.
- **Simulation Script**: Run the existing simulation script to test integration flows within the sandbox:
  ```bash
  python3 keploy_sim.py
  ```
- **Recording Traffic**: Capture API interactions and generate test cases/mocks automatically (requires appropriate kernel support for eBPF or containerized execution):
  ```bash
  keploy record -c "your-app-command"
  ```
- **Replaying Tests**: Replay recorded test cases and verify application behavior against captured mocks:
  ```bash
  keploy test -c "your-app-command" --delay 1
  ```

## Limitations
- **Environment Constraints**: Relies heavily on eBPF capabilities under the hood, which may require specific Linux kernel versions or privileged container permissions when running in restricted sandboxes.
- **Traffic Dependency**: Relies on actual runtime traffic or invocation flows to generate test cases; unexercised code paths or edge cases not hit during recording will not generate corresponding tests.
- **Complex Statefulness**: Distributed systems with highly dynamic, non-deterministic states may require custom mock assertions or manual adjustments to generated YAML test files.