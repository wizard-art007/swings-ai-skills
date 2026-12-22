---
name: pierridotite-mobile-agent-testers
description: AI testers that use your mobile app like real users. 20 Claude Code agents on 20 iOS and Android phones, in parallel, on GitHub Actions. They report broken flows, translation, layout and accessibility
source: https://github.com/pierridotite/mobile-agent-testers
license: MIT
stars: 5180
language: Python
topics: accessibility-testing, ai-agents, ai-testing, android, android-emulator, claude, claude-code, e2e-testing, exploratory-testing, expo, flutter, github-actions, ios, ios-simulator, llm, mobile-testing, qa, react-native, test-automation, ui-testing
saved: 2026-12-22
---

# pierridotite/mobile-agent-testers

Automated mobile application testing framework utilizing parallel Claude Code agents across simulated iOS and Android environments.

## When to use
Use this skill for:
- Automated exploratory testing of mobile apps (React Native, Flutter, Expo).
- Detecting UI/UX regressions, layout breaks, and accessibility issues.
- Validating multilingual support and translation accuracy in mobile flows.
- Parallelized E2E testing on CI/CD (GitHub Actions) without physical device farms.

## How to use
The core orchestration is handled via Python scripts integrated with mobile simulators.

- **Initialize Simulation:**
  Run the primary simulator script to launch configured agent personas:
  `python mobile_agent_sim.py --config ./personas.json --target <app_path>`

- **Parallel Execution:**
  The framework leverages GitHub Actions workflows. To trigger a test run:
  `gh workflow run tests.yml -f platform=android -f device=pixel_7_pro`

- **Reporting:**
  Results are aggregated into a dashboard format; check the `docs/examples.md` for output structure or access the generated logs in `runs/`.

## Limitations
- **Emulator Constraints:** Performance and fidelity depend on the host runner's capacity to handle multiple Android/iOS simulators simultaneously.
- **Complexity:** Highly non-linear app flows may require custom `personas.json` definitions to ensure the agents remain on task.
- **Latency:** As an LLM-based testing solution, execution time is higher than traditional script-based automation (e.g., Appium).
- **Environment:** Requires GitHub Actions environments configured for hardware acceleration (KVM) to run emulators effectively.