---
name: cypress-io-cypress
description: Fast, easy and reliable testing for anything that runs in a browser.
source: https://github.com/cypress-io/cypress
license: MIT
stars: 51052
language: TypeScript
topics: ai-testing, automated-testing, automation, browser-automation, component-testing, cypress, e2e, e2e-testing, end-to-end-testing, integration-testing, javascript, nodejs, qa, test-automation, testing, testing-framework, testing-tools, typescript, ui-testing, web-testing
saved: 2026-11-30
---

# cypress-io/cypress

## Summary from README
Cypress is a quality platform for teams shipping modern web applications. It tests anything that runs in a browser, on your machine and in CI.
- **End-to-end and component testing** in a real browser, re-running your tests every time you save.
- **Time-travel debugging** that snapshots each step of a test, so you can go back and see exactly what happened.
- **`cypress tap`** to drive Cypress with an AI agent from your terminal, so it can run specs, read failures, and fix them as it codes.
- **Continuous runs in CI** with GitHub Actions, GitLab, CircleCI, Jenkins, and other CI providers.
- **Cypress Cloud** to replay failed CI runs with Test Replay, catch accessibility barriers, and see what your tests did.

## When to use
Use this skill when the task involves:
- Writing, executing, or debugging end-to-end (E2E) and component tests for modern web applications.
- Browser automation, UI testing, and integration testing using JavaScript or TypeScript.
- Setting up automated QA workflows that run in local development or CI pipelines (GitHub Actions, etc.).
- Integrating AI coding agents with terminal-driven test execution (`cypress tap`) to detect and fix UI test failures.

## How to use
Run the existing simulation script to verify setup and test execution behavior within the sandbox environment:

```bash
python3 cypress_sim.py
```

To use Cypress directly in a project containing the framework:
1. Install Cypress via package manager:
   ```bash
   npm install cypress --save-dev
   ```
2. Open the Cypress Test Runner interactively:
   ```bash
   npx cypress open
   ```
3. Run Cypress tests headlessly (ideal for CI pipelines):
   ```bash
   npx cypress run
   ```

## Limitations
- **Browser Environment Only:** Cypress is strictly designed to test applications that run inside a browser; it cannot test non-browser backend services or native mobile apps directly without external tooling.
- **Single Tab / Origin Restrictions:** Historically constrained to a single tab, though modern versions handle multi-origin navigation with specific configuration (`cy.origin()`).
- **Sandbox Execution:** All generated tests and code must run strictly within the allocated sandbox environment with no unauthorized external network requests or secrets exposure.