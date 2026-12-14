"""Phase 6 F3h tests (6 Dec): the milestone prompt lists the interface the fixed tests use (names, call shapes, result
keys and attributes); only the fixed tests decide a milestone, and the model's own extra tests that fail are removed
after a pass; the open-PR list and the owner's to-do are read again at the end of the run, so the dashboard is not a
run behind; the dashboard shows the milestone pass rate. No LLM or network call is made."""
import os, sys, json, tempfile, datetime
from pathlib import Path
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine"))
import swings_core as sc
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "contract_text"):
    print("PASS (skipped: this engine has no Phase 6 F3h yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
sc._RUN["id"] = "p6m-run"

# ---- (1) the interface ----
T1 = '''import sys
sys.path.insert(0, "src")
from vendor.some_tool import helper

def test_sequence():
    from app.sequence_mapper import generate_flaky_sequence, Summary as S
    r = generate_flaky_sequence("report text", mode="compact")
    assert r["nodes"] and r["edges"]["count"] == 2
    s = S(1, 2)
    assert s.total == 3 and s._hidden is None
'''
T2 = '''from app.pipeline_auditor import audit_pipeline_pr
def test_audit():
    out = audit_pipeline_pr({"a": 1})
    assert out["file_count"] == 1 and out["risk"] in ("low", "high")
'''
c = sc._test_contract(T1)
g = c.get("app.sequence_mapper", {}).get("generate_flaky_sequence", {})
expect(set(c) == {"app.sequence_mapper"}, f"T1 only app modules are part of the interface: {sorted(c)}")
expect(g.get("calls") == ["1 positional, keywords mode"] and g.get("keys") == ["nodes", "edges"],
       f"T1 the call shape and the keys read from the result: {g}")
expect(c["app.sequence_mapper"].get("Summary", {}).get("attrs") == ["total"], "T1 attributes read from a result (not private ones)")
expect(sc._test_contract("def broken(:\n") == {} and sc.contract_text(["x = 1\n"]) == "",
       "T2 a test that does not parse, or uses no app module, adds nothing")
text = sc.contract_text([T1, T2])
expect(text.startswith("REQUIRED INTERFACE") and "- src/app/sequence_mapper.py must define `generate_flaky_sequence`" in text
       and "- src/app/pipeline_auditor.py must define `audit_pipeline_pr`" in text and "'file_count'" in text,
       "T2 the prompt block names each module, function and result key")

# ---- the milestone task: prompt and gate ----
tmp = Path(tempfile.mkdtemp(prefix="p6m-"))
p = {"id": "pm1", "slug": "proj-p6m", "title": "Flaky mapper", "goal": "map flaky tests", "status": "active",
     "milestones": [{"n": 1, "name": "audit", "goal": "audit a pipeline", "status": "done", "test": T2},
                    {"n": 2, "name": "sequence", "goal": "sequence diagram", "status": "todo", "test": T1}]}
saved = {k: getattr(sc, k) for k in ("load_projects", "_install_tests", "_vendor_api", "_app_sources", "_project_dir",
                                     "_prune_extra_tests", "commit_skills")}
seen = {}
def fake_attempt(workdir, prompt, goal, test_cmd, **kw):
    seen.update(prompt=prompt, test_cmd=test_cmd)
    return True
real_attempt = sc.agent._attempt
sc.load_projects = lambda: [p]
sc._install_tests = lambda p_, upto: None
sc._vendor_api = lambda p_: "(none)"
sc._app_sources = lambda p_: "(empty package)"
sc._project_dir = lambda p_: tmp
sc._prune_extra_tests = lambda p_: seen.setdefault("pruned", p_["slug"])
sc.agent._attempt = fake_attempt
try:
    ok = sc._milestone_task({"skill_name": "x"}, {"project": "pm1", "milestone": 2})
finally:
    sc.agent._attempt = real_attempt
    for k, v in saved.items():
        setattr(sc, k, v)
expect(ok and "REQUIRED INTERFACE" in seen.get("prompt", "") and "generate_flaky_sequence" in seen["prompt"]
       and "audit_pipeline_pr" in seen["prompt"], "T3 the milestone prompt lists the interface of this and earlier milestones")
expect("--ignore-glob=*test_extra_*" in seen.get("test_cmd", []), "T3 only the fixed tests decide the milestone")
expect(seen.get("pruned") == "proj-p6m", "T3 after a pass the model's extra tests are checked")
expect(getattr(sc.TASK_HANDLERS["milestone"], "__wrapped__", None) is sc._milestone_task,
       "T3 the milestone task kind uses the new handler (with experience recording)")

# ---- (2) a failing extra test never blocks, and is removed after a pass ----
(tmp / "src" / "app").mkdir(parents=True, exist_ok=True)
(tmp / "tests").mkdir(exist_ok=True)
(tmp / "src" / "app" / "__init__.py").write_text("")
(tmp / "src" / "app" / "calc.py").write_text("def add(a, b):\n    return a + b\n")
(tmp / "tests" / "test_m1.py").write_text("import sys\nsys.path.insert(0, 'src')\nfrom app.calc import add\n\n"
                                         "def test_add():\n    assert add(1, 2) == 3\n")
(tmp / "tests" / "test_extra_good.py").write_text("import sys\nsys.path.insert(0, 'src')\nfrom app.calc import add\n\n"
                                                 "def test_more():\n    assert add(2, 2) == 4\n")
(tmp / "tests" / "test_extra_bad.py").write_text("def test_wrong():\n    assert 1 == 0\n")
gate = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--ignore-glob=*test_extra_*", "tests"]
ok_gate, out_gate = sc.run_sandboxed(tmp, gate, memory_mb=2048)
expect(ok_gate, f"T4 a failing extra test does not fail the gate: {out_gate.strip().splitlines()[-1:] if out_gate else ''}")
commits = []
sc._project_dir = lambda p_: tmp
sc.commit_skills = lambda msg: commits.append(msg)
try:
    removed = sc._prune_extra_tests(p)
finally:
    sc._project_dir, sc.commit_skills = saved["_project_dir"], saved["commit_skills"]
expect(removed == ["tests/test_extra_bad.py"] and not (tmp / "tests" / "test_extra_bad.py").exists()
       and (tmp / "tests" / "test_extra_good.py").exists() and commits,
       f"T4 after a pass the failing extra test is removed and committed, the passing one kept: {removed}")

# ---- (3) the end of the run ----
saved2 = {k: getattr(sc, k) for k in ("_pr_sync_end_before_f3h", "pr_flow_on", "open_swing_prs")}
sc._pr_sync_end_before_f3h = lambda: "synced"
sc.pr_flow_on = lambda: True
sc.open_swing_prs = lambda: [{"number": 35, "head": {"ref": sc.PR_PREFIX + "compliance"}},
                             {"number": 36, "head": {"ref": sc.PR_PREFIX + "project/markdown-agent-skills"}}]
sc._PR["open"] = []
sc._OWNER_TODO.update(run="p6m-run", items=[{"id": "stale"}])
try:
    r = sc.pr_sync_end()
finally:
    for k, v in saved2.items():
        setattr(sc, k, v)
expect(r == "synced" and [x["number"] for x in sc._PR["open"]] == [35, 36] and sc._OWNER_TODO["run"] is None,
       "T5 at the end of the run the open PRs and the owner's to-do are read again")

# ---- (4) the milestone rate ----
now = datetime.datetime.now()
ex = [{"kind": "milestone", "outcome": "done", "ts": (now - datetime.timedelta(hours=5)).isoformat(timespec="minutes")},
      {"kind": "milestone", "outcome": "failed", "ts": (now - datetime.timedelta(hours=30)).isoformat(timespec="minutes")},
      {"kind": "milestone", "outcome": "done", "ts": (now - datetime.timedelta(days=5)).isoformat(timespec="minutes")},
      {"kind": "write_tool", "outcome": "failed", "ts": now.isoformat(timespec="minutes")}]
real_load = sc._load_experiences
sc._load_experiences = lambda limit=2000: ex
try:
    expect(sc.milestone_rate() == (1, 2), f"T6 milestone tasks of the last 2 days only: {sc.milestone_rate()}")
    try:
        sc.DASHBOARD_FILE.parent.mkdir(parents=True, exist_ok=True)   # the private log folder of a real run
        sc.build_dashboard()
        dash = sc.DASHBOARD_FILE.read_text(encoding="utf-8") if sc.DASHBOARD_FILE.exists() else ""
        expect("Milestones, last 2 days: 1 of 2 passed (50%; target over 70%)" in dash,
               "T6 the dashboard shows the milestone pass rate")
    except Exception as e:
        expect(False, f"T6 the dashboard builds: {type(e).__name__}: {e}")
finally:
    sc._load_experiences = real_load

expect({"_milestone_task", "contract_text", "_prune_extra_tests", "pr_sync_end", "build_dashboard"} <= sc.HEAL_PROTECTED,
       "T7 protected from self-fixes")

print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
