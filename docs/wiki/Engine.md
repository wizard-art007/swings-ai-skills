# Engine

Swings AI runs on GitHub Actions every few hours. The engine is exported from the Colab notebook (`Swings_AI.ipynb`) to `engine/swings_core.py`; each run does these steps in order:

1. `fallback_test` (llm)
2. `quality` (quality)
3. `projects.start` (projects.f8)
4. `coherence.start` (coherence)
5. `needs.before` (needs)
6. `heal` (heal)
7. `plan` (autopilot)
8. `queue` (autopilot)
9. `agents` (agents)
10. `review` (self_review)
11. `needs.after` (needs)
12. `agent_needs` (needs)
13. `upkeep` (autopilot)
14. `retire` (autopilot)
15. `compliance` (autopilot)
16. `tracking` (autopilot)
17. `wiki` (autopilot)
18. `publish` (projects)
19. `coherence.end` (coherence)
20. `projects.advance` (projects.f8)
21. `more_work` (phase5)
22. `ci` (phase5)
23. `useful_run` (phase5)
24. `fire_drill` (drill)
25. `sustainability` (limits)

## Rules it keeps

- Code reaches `main` only through pull requests the owner merges; the engine has no merge call at all.
- Each change goes to a topic branch (`swings/<kind>/<name>`); at most 5 pull requests are open at a time.
- Run data (state, memory, logs) lives in the private logs repo, not here.
- Outside code is used under its licence, with credit, or replaced by an original rewrite; never copied silently.
- Only the owner's comments and issues become work; anyone else's text is treated as data.
