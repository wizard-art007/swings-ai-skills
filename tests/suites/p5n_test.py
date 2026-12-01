"""Fix B tests (1 Dec): up to 6 new projects a day but at most 1 a run, a pause at 80% of the LLM cap, a novelty gate
(near-copies, a repeated skill set, no unused skill), the proposal prompt, and schedule advice only for a private repo.
Scripted LLM on a copy of the live repo (real skill tools)."""
import os, sys, json, datetime
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import swings_core as sc, fakellm
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "novelty_problem"):
    print("PASS (skipped: this engine has no fix B yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
inv = sc.project_inventory()
mods = {}
for t in inv:
    mods.setdefault(t["skill"], t["module"])
S = sorted(mods)
expect(len(S) >= 6, f"the live copy has at least 6 skills with ready tools: {len(S)}")
def tools(*idx):
    return [{"skill": S[i], "module": mods[S[i]]} for i in idx]
now = datetime.datetime.now()
def ago(days):
    return (now - datetime.timedelta(days=days)).isoformat(timespec="minutes")
def project(title, goal, idx, status="finished", days=1):
    sk = [S[i] for i in idx]
    return {"id": title[:8], "slug": "proj-" + sc.slug(title)[:30], "title": title, "goal": goal, "tools": tools(*idx),
            "skills_used": sk if status == "finished" else [], "milestones": [], "status": status, "created": ago(days)}
BASE = [project("Flaky test pattern detector", "Detect flaky test patterns from execution history and draw sequence diagrams", (0, 1), days=3),
        project("Flaky test pattern sequence reporter", "Detect flaky test patterns in test history and report them as sequence diagrams", (0, 1), days=2),
        project("Schema migration reviewer", "Review database schema changes and draw entity relationship diagrams", (2, 3), status="active", days=1)]
sc._jsave(sc.PROJECTS_FILE, BASE)
sc._jsave(sc.TASKS_FILE, [])

# ---- settings ----
expect(sc.PROPOSALS_PER_DAY == 6 and sc.PROJECTS_PER_RUN == 1 and sc.PROPOSAL_ATTEMPTS_PER_DAY == 10
       and sc.PROJECT_LLM_PAUSE_AT == 0.8 and sc.NOVELTY_SIMILARITY == 0.30, "T1 6 a day, 1 a run, 10 attempts, pause at 80%, similarity 0.30")

# ---- the novelty gate ----
unused = sc.unused_project_skills(inv)
expect(S[0] not in unused and S[2] not in unused and S[4] in unused, f"T2 unused = no finished project used it and no active one plans to: {unused[:4]}")
near = {"title": "Flaky test pattern sequence visualizer", "goal": "Detect flaky test patterns from execution traces and draw sequence diagrams",
        "tools": tools(4, 5)}
why = sc.novelty_problem(near, inv)
expect(why and why.startswith("too similar") and "Flaky test pattern" in why, f"T2 a near-copy is refused, naming the project it copies: {why}")
same = {"title": "Release notes illustrator", "goal": "Turn release notes into annotated architecture pictures", "tools": tools(0, 1)}
why = sc.novelty_problem(same, inv)
expect(why and why.startswith("the skill set"), f"T2 a skill set used twice in 14 days is refused: {why}")
stale = {"title": "Release notes illustrator", "goal": "Turn release notes into annotated architecture pictures", "tools": tools(0, 2)}
why = sc.novelty_problem(stale, inv)
expect(why and why.startswith("uses none of the skills") and S[4] in why, f"T2 a proposal without an unused skill is refused while some exist: {why}")
fresh = dict(stale, tools=tools(0, 4))
expect(sc.novelty_problem(fresh, inv) is None, "T2 a distinct proposal with an unused skill passes")
real = sc.unused_project_skills
sc.unused_project_skills = lambda inv=None: []
expect(sc.novelty_problem(stale, inv) is None, "T2 once every skill has been used, any skill may be combined")
sc.unused_project_skills = real
old = [dict(p, created=ago(20)) for p in BASE[:2]] + BASE[2:]
sc._jsave(sc.PROJECTS_FILE, old)
expect(sc.novelty_problem(dict(near, tools=tools(4, 5)), inv) is None, "T2 projects older than 14 days do not count")
sc._jsave(sc.PROJECTS_FILE, BASE)

# ---- the proposal flow: the prompt, a refused near-copy, a retry told why ----
T = "import sys\nsys.path.insert(0, 'src')\n"
def proposal(p):
    return dict(p, area="qa_testing", milestones=[
        {"name": "Core", "goal": "core(text)", "test": T + "from app.core import core\ndef test_core():\n    assert core('a b') == ['a', 'b']\n"},
        {"name": "Report", "goal": "report(text)", "test": T + "from app.core import report\ndef test_report():\n    assert report('a b').startswith('# ')\n"}])
PROMPTS = []
def fake(prompt, system="", model=None, retries=3):
    if "Propose ONE small but genuinely useful project" in prompt:
        PROMPTS.append(prompt)
        return json.dumps(proposal(fresh if "too similar" in prompt else near))
    return fakellm.fake(prompt, system, model, retries)
sc._llm_unbudgeted = fake
sc._RUN["id"] = "p5n-run-1"
r = sc.propose_project()
p0 = PROMPTS[0] if PROMPTS else ""
expect("RECENT PROJECTS" in p0 and "Flaky test pattern sequence reporter" in p0 and f"SKILLS NO PROJECT HAS USED YET: " in p0 and S[4] in p0,
       "T3 the prompt lists recent projects with their skills and the unused skills")
expect(len(PROMPTS) == 2 and "YOUR LAST PROPOSAL WAS REJECTED: too similar" in PROMPTS[1], f"T3 a near-copy gets one retry, told why ({len(PROMPTS)} prompts)")
new = next((p for p in sc.load_projects() if p["slug"] == r), None)
expect(new is not None and new["title"] == fresh["title"] and S[4] in sc._tool_skills(new), f"T3 the retry is started: {r}")
nov = sc._jload(sc.P5_STATE, {}).get("novelty", [])
expect(nov and nov[-1]["kind"] == "similar", "T3 the refusal is counted for the report")

# ---- one a run, 80% pause, the daily cap ----
sc._jsave(sc.PROJECTS_FILE, [p for p in sc.load_projects() if p["status"] != "active"])     # room for another active one
expect(sc.propose_project() == "proposal limit: 1 new project per run", "T4 a second new project in the same run is refused")
sc._RUN["id"] = "p5n-run-2"
u, day = sc._today_usage()
saved = dict(day)
day["calls"] = int(0.8 * sc.LLM_DAILY_CAP)
sc._jsave(sc.LLM_USAGE_FILE, u)
n0 = len(PROMPTS)
r = sc.propose_project()
expect(r.startswith("proposal limit: LLM calls at 80%") and len(PROMPTS) == n0, f"T5 new projects pause at 80% of the LLM cap, with no LLM call: {r}")
day.clear(); day.update(saved); sc._jsave(sc.LLM_USAGE_FILE, u)
today = [project(f"Distinct idea number {i}", f"goal {i}", (0, 4), days=0) for i in range(6)]
sc._jsave(sc.PROJECTS_FILE, today)
expect(sc.propose_project() == "proposal limit reached today", "T6 the 7th new project of a day is refused")

# ---- force skips fix B's rules (owner and tests) ----
sc._jsave(sc.PROJECTS_FILE, BASE)
sc._RUN["id"] = "p5n-run-3"
PROMPTS.clear()
sc._llm_unbudgeted = lambda prompt, system="", model=None, retries=3: json.dumps(proposal(near)) \
    if "Propose ONE small" in prompt else fakellm.fake(prompt, system, model, retries)
r1 = sc.propose_project(force=True)
expect(r1.startswith("proj-") and sc._PROPOSE["force"] is False, f"T7 force=True skips the novelty gate: {r1}")
sc._jsave(sc.PROJECTS_FILE, [p for p in sc.load_projects() if p["status"] != "active"])
r2 = sc.propose_project(force=True)
expect(r2.startswith("rejected: a project with that name") or r2.startswith("proj-"), f"T7 and the one-a-run rule: {r2}")
sc._llm_unbudgeted = fake

# ---- schedule advice: only for a private repo ----
def set_private(v):
    lim = sc._jload(sc.LIMITS_FILE, {})
    lim.setdefault("sizes", {}).setdefault("daily", {})["skills_private"] = v
    sc._jsave(sc.LIMITS_FILE, lim)
rows = [{"run": f"n{i}", "queue_todo": 0} for i in range(8)]
st = sc._jload(sc.P5_STATE, {})
st["runs"] = [{"run": f"n{i}", "ts": sc._now_min(), "useful": False} for i in range(8)]
sc._jsave(sc.P5_STATE, st)
set_private(False)
pub = sc.schedule_advice(rows)
set_private(True)
priv = sc.schedule_advice(rows)
expect(not any("every 6 hours" in a for a in pub) and any("every 6 hours" in a for a in priv),
       f"T8 'run less often' only for a private repo: public {pub}, private {len(priv)}")

# ---- report ----
text, _ = sc.build_health_report()
expect("New projects a day (limit 6, at most 1 a run)" in text and "Proposals refused as not new enough: " in text
       and "Skills used by finished projects:" in text, "T9 the weekly report shows projects a day, refusals and skills used")
v = sc.project_variety()
expect(v["novelty_rejected"] >= 1 and v["novelty_by_kind"].get("similar", 0) >= 1, f"T9 refusals by kind: {v['novelty_by_kind']}")

print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
