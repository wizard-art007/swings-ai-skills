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

Use this skill when the task involves: ai-agents, android, google, test-automation, testing.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
Let AI assistants and test suites use real phones like a human. English • 中文文档 • Workflow Showcase • Quick Start • MCP for IDEs • Benchmarks • Discord Community Live Demo: Setup driving routes and calculate total durations in Google Maps, then open YouTube to play a Coldplay song. ## Key Highlights * **Cross-App Automation**: Executes testing workflows and everyday tasks on Android from natural language instructions. * **Multimodal Targeting**: Uses element indices when available, with coordinate and visual locating fallbacks for custom interfaces. * **IDE Diagnostics**: **Model Context Protocol (MCP)** integration lets **Antigravity, Claude Code, and Windsurf** drive test devices and collect **Logcat** output and screenshots. * **Flash Execution**: A reactive observe-and-act loop with asynchronous history summaries, typically **3–5s per step**. * **Pro Exploration**: Checks targets before individual actions and returns blocked actions to the Operator for recovery. Supports long-running exploratory and stability tests. * **AndroidWorld Results**: **99%+ task completion** on Google Research's **AndroidWorld** benchmark (100+ multi-step tasks). ## Antigravity × ARTEMIS: Autonomous Testing Workflow **Antigravity** uses **ARTEMIS** through MCP to turn a test request into a plan, device execution, and a diagnostic report: 1. Prompt Input (Task Dispatch) Describe your test scenario and target metrics in Antigravity 2. Test Plan Generation Formulates a step-by-step test plan & [...]
