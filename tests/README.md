# Swings AI tests

`python tests/run_tests.py` runs the 25 suites (about 40 s); `--full` adds the 6-run simulated regression (about 3 min).
Each suite runs on a throwaway copy of this repo with no tokens and a scripted stand-in for Gemini, so tests never
touch GitHub, Gemini or the live state.

| Suite | What it proves |
|---|---|
| lc_test | Long-term coherence: decision ledger, consistency guard, charter, monthly plan, invariants |
| f6_test, f6_tamper | Need-driven scouting closes gaps, and rewritten acceptance tests are caught |
| f7_test | Experiments become folders in one projects repo; graduation rules |
| pub_direct_test | The publisher runs with no LLM call |
| f8_test | Real projects: proposal checks, one milestone per run, skills counted from imports |
| f9_test | Sustainability meters: Gemini quotas, GitHub reserves, weekly report, pruning |
| f10_test | Notebook sync: sync report, fix states, drift guard, IDENTICAL check |
| p5q_test | Phase 5 quality: tools graded on real repo inputs, repairs, usefulness and language in scouting |
| p5b_test | Phase 5 LLM budget: model order by value and quota left, the OpenAI-compatible fallback |
| p5r_test | Phase 5 run pipeline: same calls in the same order as the old wrapper stack; failing steps are isolated |
| p5d_test | Phase 5 fire drill (fix, keep, revert on a throwaway copy) and the owner dashboard |
| p5_test | Phase 5: experiments built on skill tools, the end-of-run work pass, useful runs, the CI result in the report |
| p5n_test | Fix B: projects a day and a run, the 80% LLM pause, the novelty gate, schedule advice only for a private repo |
| p5c_test | Fix C: agent needs keyed and judged on fresh evidence, the softer repeated-call guard, the one-time cleanup |
| p5x_test | Fix D: routing of important LLM work, bare asserts wrapped, projects closing capability needs, the small batch |
| p6a_test | Phase 6 F1: a Groq 429 waited out once, idle skills retired when full, proposals steered off repeated themes |
| p6b_test | Phase 6 F2: run data moves to the private logs repo and back each run; main keeps only code; agent counters split out |
| p6c_test | Phase 6 F3: code goes to topic branches and pull requests, never to main; the engine never merges; the 5-PR queue; owner-only feedback |
| p6s_test | Phase 6 F3b: licence files and provenance, quarantine, scans, the copy check and original rewrites, the supervisor's verdicts |
| p6h_test | Phase 6 F3c: each project's vendored skill folder says who wrote the tools and where the skill came from; capped backfill in the one compliance PR; no tests run for notice-only changes |
| p6t_test | Phase 6 F3d: needs, quarantines and project milestones as labelled issues and milestones; one issue each, closed never deleted, write budget; only the owner's issues and comments become needs |
| p6w_test | Phase 6 F3e: wiki pages from the engine's data (no LLM), stable, cleaned, no project details; once a day; one 'docs' PR; the wiki workflow copies docs/wiki only from main |
| p6k_test | Phase 6 F3f: the conflict agent (generated files, JSON, LLM code merge checked by tests; need + plan; redo after 3 tries), branches that clash with each other wait, compliance/docs PRs outside the 5, graduation by request, the owner's to-do list, one rolling publish PR |
| p6d_test | Phase 6 F4: requests go through the logging proxy; private addresses, other ports and budgets refused (never failing the run); allow-listed sandbox environment; the secret probe; closed without the firewall |
| p6g_test | Phase 6 F3g: important work tries the strong model with the best 3-day results first; a model failing today waits; failed calls keep a redacted message; internal needs close after 3 reviews without them and park after 7 days |
| p6m_test | Phase 6 F3h: the milestone prompt lists the interface the fixed tests use; only the fixed tests decide, failing extra tests of the model are removed after a pass; the dashboard is built from the end of the run and shows the milestone pass rate |
| p6p_test | Phase 6 F3i: the fallback is a pool (more models on the same provider, an optional second provider); a per-minute 429 moves to the next model at once; a daily 429 or retired model ends that model for the day; members ordered by results; keys never stored |

Since Phase 6 F2 this repo carries no run data (it lives in the private logs repo). A copy without it gets the frozen
snapshot in `support/fixture_data.tar.gz` (state, memory, queue and experiments as of 4 Dec 2026), so CI and the Colab
gate test against the same data every time.

CI: `.github/workflows/tests.yml` (written by notebook Cell 15) runs `--full` on every engine or test change, daily,
and on demand. Cell 15 runs the quick suites on the candidate engine before every export.
