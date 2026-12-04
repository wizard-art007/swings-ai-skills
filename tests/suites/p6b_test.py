"""Phase 6 F2 tests (4 Dec): run data moves to the private logs repo the first time (pushed before main stops tracking
it), comes in from there at every run start and goes back out with every logs push; a run with no reachable logs repo
and no data stops before doing work; agents keep their definitions in agents/*.json and their run counters in
state/agent_runtime.json. A fake logs remote on a copy of the live repo; nothing leaves."""
import os, sys, json, shutil
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import swings_core as sc
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "data_in"):
    print("PASS (skipped: this engine has no Phase 6 F2 yet)")
    print("RESULT ALL PASS"); sys.exit(0)

D = sc.SKILLS_DIR
expect(set(sc.DATA_PATHS) >= {"state", "memory", "tasks.json", "experiments.json", "agent_log.md"}
       and not {"registry.json", "archive.json", "agents", "engine", "experiments"} & set(sc.DATA_PATHS),
       "T1 data paths: state, memory, queue, logs; registry, archive, agents, engine and project code stay code")
gi0 = D / ".gitignore"                                          # since 4 Dec the live repo has migrated: rebuild the
if gi0.exists() and sc.DATA_MARK in gi0.read_text():           # pre-migration state (data tracked) so the migration is
    keep = gi0.read_text().split(sc.DATA_MARK)[0].rstrip("\n")   # tested the same way before and after it
    gi0.write_text(keep + "\n")
sc.init_skill_versioning()                                     # a git repo, as on the runner
tracked0 = sc.git(["ls-files", "--", "state"], D).stdout.split()
expect(len(tracked0) > 10, f"T1 before F2 main tracks the state files: {len(tracked0)}")

# ---- a fake private logs remote ----
PUSHES = []
REMOTE = {"answer": "ready", "push": "pushed"}
def fake_sync(push=False):
    sc.PRIVATE_LOG_DIR.mkdir(parents=True, exist_ok=True)
    if push:
        PUSHES.append(sorted(os.listdir(sc.DATA_HOME)) if sc.DATA_HOME.exists() else [])
        return REMOTE["push"]
    if REMOTE["answer"] == "boom":
        raise RuntimeError("clone failed")
    return REMOTE["answer"]
plain_sync = sc._log_sync_before_f2
sc._log_sync_before_f2 = fake_sync
shutil.rmtree(sc.DATA_HOME, ignore_errors=True)
proj0 = (sc.STATE_DIR / "projects.json").read_text()

# ---- first run: the push fails, so nothing is taken off main ----
REMOTE["push"] = "push failed: remote rejected"
sc.start_run_log("p6b")
expect(sc._DATA["mode"] == "local" and sc.git(["ls-files", "--", "state"], D).stdout.split() == tracked0,
       f"T2 the logs push failed: main keeps tracking the data this run ({sc._DATA})")
# ---- first run: migration ----
REMOTE["push"] = "pushed"
shutil.rmtree(sc.DATA_HOME, ignore_errors=True); PUSHES.clear()
sc.start_run_log("p6b")
expect(sc._DATA["mode"] == "logs" and sc._DATA["migrated"] and PUSHES and "state" in PUSHES[0] and "tasks.json" in PUSHES[0],
       f"T3 the first run copies the data into the logs repo and pushes it at once: {PUSHES[:1]}")
expect((sc.DATA_HOME / "state" / "projects.json").read_text() == proj0, "T3 the copy is exact")
expect(sc.git(["ls-files", "--", *sc.DATA_PATHS], D).stdout.split() == [] and (sc.STATE_DIR / "projects.json").exists(),
       "T3 then main stops tracking every data path; the files stay on disk")
gi = (D / ".gitignore").read_text()
expect(sc.DATA_MARK in gi and "/state/" in gi and "/tasks.json" in gi and "/registry.json" not in gi, "T3 .gitignore lists the data paths")
sc.commit_skills("p6b: data moved")
expect("state/projects.json" not in sc.git(["ls-files"], D).stdout, "T3 the commit removes the data from the tree")
(sc.STATE_DIR / "p6b_probe.json").write_text("{}")
sc.commit_skills("p6b: a data write")
expect("p6b_probe" not in sc.git(["ls-files"], D).stdout, "T3 new data files are not committed")
(sc.STATE_DIR / "p6b_probe.json").unlink()

# ---- every later run: data comes in from the logs repo ----
data = json.loads((sc.DATA_HOME / "state" / "projects.json").read_text())
data.append({"id": "p6b", "slug": "proj-p6b-from-logs", "title": "from logs", "status": "finished", "created": sc._now_min(), "milestones": [], "tools": []})
(sc.DATA_HOME / "state" / "projects.json").write_text(json.dumps(data))
(sc.STATE_DIR / "projects.json").write_text("[]")
r = sc.start_run_log("p6b")
expect(any(p.get("slug") == "proj-p6b-from-logs" for p in sc.load_projects()) and sc._DATA["mode"] == "logs",
       "T4 a run start loads the data from the private logs repo")
# ---- and goes back out with the push ----
sc._jsave(sc.TASKS_FILE, [{"kind": "p6b", "status": "todo"}])
(sc.MEMORY_DIR / "p6b_gone.json").write_text("{}")
sc.data_out(); (sc.MEMORY_DIR / "p6b_gone.json").unlink()
PUSHES.clear()
sc._log_repo_sync(push=True)
expect(json.loads((sc.DATA_HOME / "tasks.json").read_text()) == [{"kind": "p6b", "status": "todo"}] and PUSHES,
       "T5 the logs push takes this run's data with it")
expect(not (sc.DATA_HOME / "memory" / "p6b_gone.json").exists(), "T5 deletions reach the logs repo too (an exact mirror)")

# ---- no reachable logs repo ----
REMOTE["answer"] = "boom"
try:
    sc.start_run_log("p6b"); r = "ran"
except sc.DataUnavailable as e:
    r = "stopped"
expect(r == "ran" and sc._DATA["mode"] == "local", "T6 logs unreachable but the data is here: the run goes on with it")
for p in ("state", "memory"):
    shutil.move(str(D / p), str(D / (p + ".bak")))
try:
    sc.start_run_log("p6b"); r = "ran"
except sc.DataUnavailable as e:
    r = str(e)
expect("stops before doing work" in r, f"T6 logs unreachable and no data here: the run stops before any work: {r[:80]}")
for p in ("state", "memory"):
    shutil.move(str(D / (p + ".bak")), str(D / p))
REMOTE["answer"] = "no token: logs kept locally only"
sc.start_run_log("p6b")
expect(sc._DATA["mode"] == "local", "T7 no token (tests, local use): the data in the folder is used as is")
REMOTE["answer"] = "ready"
sc.IN_COLAB = True
shutil.rmtree(sc.DATA_HOME)
expect(sc.data_in().startswith("no data") and not sc.DATA_HOME.exists(), "T7 Colab never moves data (only the runner migrates)")
sc.IN_COLAB = False

# ---- agents: definition and run counters apart ----
ags = sc.load_agents()
name = sorted(ags)[0]
a = ags[name]
runs0 = a.stats.get("runs", 0)
sc.save_agent(a)
f = sc.AGENTS_DIR / f"{name}.json"
d = json.loads(f.read_text())
rt = sc._jload(sc.AGENT_RUNTIME_FILE, {})
expect("stats" not in d and "last_run" not in d and rt[name]["stats"]["runs"] == runs0,
       "T8 agents/<name>.json keeps the definition; stats and last_run go to state/agent_runtime.json")
before = f.read_bytes()
a.stats["runs"] = runs0 + 1; a.last_run = "2026-12-04T10:00"
sc.save_agent(a)
expect(f.read_bytes() == before, "T8 a run that only moves the counters leaves the agent file untouched (no change on main)")
b = sc.load_agents()[name]
expect(b.stats["runs"] == runs0 + 1 and b.last_run == "2026-12-04T10:00" and b.system_prompt == a.system_prompt,
       "T8 loading puts the counters back on the agent")
a.system_prompt += "\nBe brief."
sc.save_agent(a)
expect("Be brief." in json.loads(f.read_text())["system_prompt"], "T8 a definition change is still written to the agent file")
other = sorted(ags)[1]
rt = sc._jload(sc.AGENT_RUNTIME_FILE, {}); rt.pop(other, None); sc._jsave(sc.AGENT_RUNTIME_FILE, rt)
expect(sc.load_agents()[other].stats == ags[other].stats, "T8 an agent with no counters yet keeps the ones in its file (migration)")

# ---- the run order and the report ----
c15 = sc.SKILLS_DIR / "engine" / "notebook_cell15.py"
if c15.exists() and "RUN_AUTOPILOT" in c15.read_text():
    t = c15.read_text()
    run = t[t.index("RUN_AUTOPILOT"):]
    expect(run.index('commit_skills("autopilot run")') < run.index("finish_run_log(status)"),
           "T9 the last commit happens before the logs push, so its ledger lines are saved")
sc.data_out()                                                  # T7 emptied the fake logs folder
s = sc.data_status()
expect(s["mode"] in ("logs", "local") and s["still_on_main"] == 0 and "state" in s["in_logs_repo"], f"T10 data_status: {s}")
sc._DATA["mode"] = "logs"
sc.PRIVATE_LOG_DIR.mkdir(parents=True, exist_ok=True)
try:
    sc.build_dashboard()
    expect("- Run data: in the private logs repo" in sc.DASHBOARD_FILE.read_text(), "T10 the dashboard says where the data is")
except Exception as e:
    expect(False, f"T10 dashboard: {type(e).__name__}: {e}")
expect({"data_in", "data_out", "save_agent", "load_agents", "start_run_log"} <= sc.HEAL_PROTECTED, "T10 the data paths are protected from the healer")
sc._log_sync_before_f2 = plain_sync

print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
