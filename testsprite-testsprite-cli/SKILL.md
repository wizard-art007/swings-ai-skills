---
name: testsprite-testsprite-cli
description: Official TestSprite CLI — AI-powered automated testing from your terminal
source: https://github.com/TestSprite/testsprite-cli
license: Apache-2.0
stars: 5240
language: TypeScript
topics: ai, cli, e2e-testing, playwright, qa, test-automation, testing
saved: 2026-12-02
---

# TestSprite/testsprite-cli

## When to use
- Automating end-to-end (E2E) testing and verification workflows directly from the terminal or CI pipelines.
- Integrating AI-driven test agents into coding agent loops to verify frontend and backend behaviors against live applications.
- Detecting, investigating, and resolving UI or functional regressions with structured failure reports (failed step, cause, and suggested fix).
- Working within QA and test automation environments utilizing Playwright and Node.js (Node 20.19+, 22.13+, or 24+).

## How to use
The official CLI bridges your coding agent or terminal with the TestSprite verification platform.

1. **Ensure Repository & Dependencies:**
   - Clone or access the skill source via `ensure_repo(testsprite-testsprite-cli)`.
   - Ensure Node.js meets the required version criteria (Node.js 20.19+, 22.13+, or 24).

2. **Run Simulations & Commands:**
   - Use the existing simulation helper script for validation and test flows:
     ```bash
     python3 testsprite_sim.py
     ```
   - Execute CLI commands as specified in the package documentation to initialize and run test suites against your live target application.

## Limitations
- Requires a compatible Node.js runtime environment (Node.js 20.19+, 22.13+, or 24+).
- Operates against live application targets or cloud verification services, meaning network access and valid authentication/API keys may be required for full remote test execution.
- Sandboxed execution is strictly required; any generated code or test runs must operate within designated sandbox guard rails.