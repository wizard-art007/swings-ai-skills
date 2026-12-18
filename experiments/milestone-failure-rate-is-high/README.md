# Milestone Failure Rate Analyzer & Diagnostic Visualizer

## Idea & Motivation
High failure rates during milestone execution and experimental builds often stem from intermittent failures (flakiness) and unclear step dependencies. Building on past lessons regarding sandbox diagnostics and strict test assertions, this experimental project investigates milestone definition and execution by analyzing execution logs, detecting flakiness, and generating visual workflow/sequence diagrams to diagnose root causes.

## How It Works
1. **Flakiness Detection**: Uses `vendor.plantuml_plantuml.flake_hunter` to parse test execution logs, detect intermittent failure patterns, and flag unstable milestone steps.
2. **Diagnostic Visualization**: Converts milestone execution flows into structured Mermaid and PlantUML diagrams using `vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper` and `vendor.mermaid_js_mermaid.mermaid_helper` to inspect execution paths.
3. **Offline Verification**: Operates entirely offline with robust pytest coverage ensuring strict adherence to sandbox security and test verification.

## Skill Tools Used
- `vendor.plantuml_plantuml.flake_hunter`: Used for `detect_flaky_patterns` and `generate_flake_sequence` to analyze why milestone test runs fail intermittently.
- `vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper`: Used for `parse_text_description`, `build_pattern_spec`, and `to_mermaid` to visualize milestone execution graphs.

## How to Run
```bash
python3 -m pytest tests/
```

## What Was Learned
- Analyzing milestone logs helps isolate whether failures are systematic or purely flaky.
- Combining flakiness detection with automated diagram generation provides immediate visual feedback on unstable build steps without violating sandbox constraints.
