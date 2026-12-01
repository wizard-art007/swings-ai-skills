---
name: google-artemis
description: ARTEMIS turns natural-language instructions into reliable Android automation. It automates end-to-end workflows, captures logs, and integrates seamlessly with AI coding assistants such as Antigravity,
source: https://github.com/google/artemis
license: Apache-2.0
stars: 18274
language: Python
topics: ai-agents, android, google, test-automation, testing
saved: 2026-11-30
---

# google/artemis

## When to use
- Automated end-to-end testing and workflow execution on Android devices using natural-language instructions.
- Cross-app automation, stability tests, and long-running exploratory testing scenarios.
- Integrating Android device testing, Logcat capture, and screenshot diagnostics into AI coding assistants (e.g., Antigravity, Claude Code, Windsurf) via the Model Context Protocol (MCP).

## How to use
Run the existing simulation/integration script within the sandbox:
```bash
python artemis_sim.py
```
To utilize ARTEMIS programmatically or via MCP in your agent workflows, ensure the repository source is loaded (`ensure_repo(skill)`) and configure the MCP server connection to bridge your IDE/assistant with the target Android emulator or physical device.

## Limitations
- Requires an active Android device or emulator configured and reachable via ADB.
- Performance and step execution speed (typically 3–5s per step) depend on device hardware or emulator responsiveness.
- Custom graphical interfaces without standard element indices fall back to coordinate and visual locating, which can occasionally increase failure rates on highly dynamic layouts.