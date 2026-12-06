"""Phase 6 F1 tests (4 Dec): a Groq 429 is waited out once before flash-lite answers, idle skills are retired when every
slot is full (never protected ones, never below 27, not scouted back for 30 days), and proposals are steered off
repeated themes and areas. Scripted LLM and a fake provider on a copy of the live repo; nothing leaves."""
import os, sys, json, datetime
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import swings_core as sc, fakellm
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "retire_idle_skills"):
    print("PASS (skipped: this engine has no Phase 6 F1 yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
expect(sc.GROQ_RETRY_MAX_WAIT == 20 and sc.RETIRE_MIN_ACTIVE == 27 and sc.RETIRE_PER_DAY == 2 and sc.RETIRE_PER_WEEK == 4
       and sc.RETIRE_COOLDOWN_DAYS == 30 and sc.THEME_MIN_PROJECTS == 4, "T1 settings: 20 s wait, keep 27, 2 a day, 4 a week, 30-day cooldown")

# ======================================== F1.1 Groq retry ========================================
for k in sc.FALLBACK_KEYS:
    os.environ.pop(k, None)
os.environ.update(SWINGS_FALLBACK_BASE_URL="https://llm.example.invalid/v1", SWINGS_FALLBACK_MODEL="m", SWINGS_FALLBACK_API_KEY="k")
class R:
    def __init__(self, code, content="", text="", headers=None):
        self.status_code, self.ok, self.text, self.headers = code, 200 <= code < 300, text, headers or {}
        self._d = {"choices": [{"message": {"content": content}}]}
    def json(self): return self._d
QUEUE, SLEPT = [], []
def fake_post(url, headers=None, json=None, timeout=None):
    return QUEUE.pop(0)
plain_post, plain_sleep = sc.requests.post, sc._groq_sleep
sc.requests.post = fake_post
sc._groq_sleep = lambda s: SLEPT.append(s)
def day():
    return dict(sc._fallback_today()[1])

d0 = day()
QUEUE[:] = [R(429, text="Rate limit reached on tokens per minute (TPM)", headers={"retry-after": "5"}), R(200, "<think>x</think>hello")]
out = sc._fallback_llm("x")
d1 = day()
expect(out == "hello" and SLEPT == [5.5], f"T2 a per-minute 429 is waited out once (retry-after + 0.5 s) and the retry answers: {out!r} {SLEPT}")
expect(d1.get("retries", 0) == d0.get("retries", 0) + 1 and d1.get("retry_ok", 0) == d0.get("retry_ok", 0) + 1
       and d1.get("rate_minute", 0) == d0.get("rate_minute", 0) + 1 and d1["calls"] == d0["calls"] + 2,
       "T2 the wait, its success, the 429's kind and both calls are counted")

SLEPT.clear()
QUEUE[:] = [R(429, headers={"retry-after": "2"}), R(429, headers={"retry-after": "2"})]
try:
    sc._fallback_llm("x"); r = "no error"
except Exception as e:
    r = e
expect(isinstance(r, Exception) and sc._is_infra_error(r) and "fallback LLM" in str(r) and SLEPT == [2.5],
       f"T3 a second 429 is raised as an outage after one wait, so flash-lite answers: {r} {SLEPT}")

SLEPT.clear()
QUEUE[:] = [R(429, text="Rate limit reached on requests per day (RPD): Limit 1000, Used 1000", headers={"retry-after": "3"})]
try:
    sc._fallback_llm("x"); r = "no error"
except Exception as e:
    r = e
expect(isinstance(r, sc.FallbackRateLimited) and r.kind == "daily" and SLEPT == [] and not sc.fallback_ready(),
       f"T4 a daily limit is not waited for and ends the fallback for today: {r} ready={sc.fallback_ready()}")
u, dd = sc._fallback_today(); dd.pop("used_up", None); sc._jsave(sc.FALLBACK_USAGE_FILE, u)
expect(sc.fallback_ready(), "T4 (the test clears the daily flag again)")

r0 = day().get("retry_skipped", 0)
QUEUE[:] = [R(429, headers={"retry-after": "45"})]
try:
    sc._fallback_llm("x")
except Exception:
    pass
expect(SLEPT == [] and day().get("retry_skipped", 0) == r0 + 1, "T5 a wait over 20 s is not retried, and that is counted")

QUEUE[:] = [R(429, text="Please try again in 1m2.5s")]
try:
    sc._fallback_llm("x")
except Exception:
    pass
QUEUE[:] = [R(429, text="Rate limit reached ... Please try again in 7.2s."), R(200, "ok")]
expect(sc._fallback_llm("x") == "ok" and SLEPT == [7.7], f"T6 the wait is read from the message when there is no header (62.5 s skipped, 7.2 s waited): {SLEPT}")

SLEPT.clear()
sc.CYCLE_DEADLINE = sc.time.time() + 100
QUEUE[:] = [R(429, headers={"retry-after": "2"})]
try:
    sc._fallback_llm("x")
except Exception:
    pass
expect(SLEPT == [], "T7 no waiting when the run has under 3 minutes left")
sc.CYCLE_DEADLINE = sc.time.time() + 3600
QUEUE[:] = [R(429), R(200, "fine")]
expect(sc._fallback_llm("x") == "fine" and SLEPT == [sc.GROQ_RETRY_DEFAULT_WAIT + 0.5], f"T7 a 429 that names no wait waits 3 s: {SLEPT}")
QUEUE[:] = [R(401, text="bad key")]
try:
    sc._fallback_llm("x"); r = "no error"
except Exception as e:
    r = e
expect(isinstance(r, Exception) and not sc._is_infra_error(r), "T7 a refused key is still a real error, not retried")
SLEPT.clear()
sc._fb_run()["waited"] = sc.GROQ_RETRY_RUN_BUDGET - 2
QUEUE[:] = [R(429, headers={"retry-after": "5"})]
try:
    sc._fallback_llm("x")
except Exception:
    pass
expect(SLEPT == [], "T7 no waiting once the run has waited 2 minutes in total")
sc._fb_run()["waited"] = 0
g = sc.groq_retry_stats(1)
expect(g.get("retries", 0) >= 3 and g.get("retry_ok", 0) >= 3 and g.get("rate_daily", 0) >= 1, f"T8 the week's retry stats add up: {g}")
sc.requests.post, sc._groq_sleep = plain_post, plain_sleep
for k in sc.FALLBACK_KEYS:
    os.environ.pop(k, None)

# ======================================== F1.2 idle skills ========================================
reg0, arch0 = sc._jload(sc.REGISTRY_FILE, {}), sc._jload(sc.ARCHIVE_FILE, {})
if len(reg0) < sc.MAX_ACTIVE_SKILLS:               # the live copy retires skills too (6 Dec): bring archived ones back
    for n in sorted(arch0):
        if len(reg0) >= sc.MAX_ACTIVE_SKILLS:
            break
        if n not in reg0 and (sc.SKILLS_DIR / n / "SKILL.md").exists():
            reg0[n] = {k: v for k, v in arch0[n].items() if k not in ("archived", "archived_at", "reason", "retired")}
    arch0 = {k: v for k, v in arch0.items() if k not in reg0}
    sc._jsave(sc.REGISTRY_FILE, reg0); sc._jsave(sc.ARCHIVE_FILE, arch0)
names = sorted(reg0, key=lambda n: float(reg0[n].get("score") or 0))
expect(len(reg0) == sc.MAX_ACTIVE_SKILLS, f"T9 the live copy is at the cap: {len(reg0)}")
old = datetime.date.today() - datetime.timedelta(days=20)
plain_saved = sc._skill_saved
sc._skill_saved = lambda n: old
now = datetime.datetime.now()
def ago(d):
    return (now - datetime.timedelta(days=d)).isoformat(timespec="minutes")
lo = names[:6]                                   # the six lowest scores
sc._jsave(sc.PROJECTS_FILE, [
    {"id": "a", "slug": "proj-a", "title": "A", "goal": "a", "status": "finished", "created": ago(2), "tools": [{"skill": lo[0], "module": "m"}],
     "skills_used": [lo[0]]},
    {"id": "b", "slug": "proj-b", "title": "B", "goal": "b", "status": "active", "created": ago(30), "tools": [{"skill": lo[1], "module": "m"}]},
    {"id": "c", "slug": "proj-c", "title": "C", "goal": "c", "status": "finished", "created": ago(30), "tools": [{"skill": lo[5], "module": "m"}],
     "skills_used": [lo[5]]}])
sc._jsave(sc.NEEDS_FILE, [{"id": "n1", "need": "x", "status": "open", "skill": lo[2]}])
sc._jsave(sc.CAPABILITIES_FILE, [{"id": "c1", "area": "diagrams", "name": "x", "status": "strong", "check": f"load_tool('{lo[3]}', 'm')"}])
sc._skill_saved = lambda n: datetime.date.today() if n == lo[4] else old
idle = sc.idle_skills()
expect(not set(lo[:5]) & set(idle), f"T9 protected: used by a recent project, planned by an active one, named by a need or a "
       f"capability check, or saved this week: {[n in idle for n in lo[:5]]}")
expect(lo[5] in idle and idle == sorted(idle, key=lambda n: float(reg0[n].get("score") or 0)),
       "T9 a skill only an old project used is idle; idle skills come lowest score first")
med = sorted(float(s.get("score") or 0) for s in reg0.values())
med = (med[14] + med[15]) / 2
expect(all(float(reg0[n].get("score") or 0) < med for n in idle), "T9 only skills scored below the median are idle")
st = sc._jload(sc.P5_STATE, {}); st["retired"] = []; sc._jsave(sc.P5_STATE, st)
r = sc.retire_idle_skills()
reg1, arch1 = sc._jload(sc.REGISTRY_FILE, {}), sc._jload(sc.ARCHIVE_FILE, {})
gone = sorted(set(reg0) - set(reg1))
expect(len(reg1) == 28 and gone == sorted(idle[:2]) and all(arch1[g]["reason"].startswith("idle") for g in gone),
       f"T10 at the cap, the 2 lowest idle skills are archived with the reason: {r}")
expect(all(os.path.isdir(os.path.join(sc.SKILLS_DIR, g)) for g in gone), "T10 the skill folders stay")
expect(sc.retire_idle_skills().startswith("28/30"), "T10 below the cap nothing more is retired")
sc._jsave(sc.REGISTRY_FILE, reg0)
expect(sc.retire_idle_skills() == "skills full; retirement limit reached", "T11 at most 2 a day")
st = sc._jload(sc.P5_STATE, {})
st["retired"] = [{"ts": ago(3), "skill": f"s{i}", "full_name": f"o/s{i}", "score": 1} for i in range(4)]
sc._jsave(sc.P5_STATE, st)
expect(sc.retire_idle_skills() == "skills full; retirement limit reached", "T11 at most 4 a week")
st["retired"] = []; sc._jsave(sc.P5_STATE, st)
sc.RETIRE_PER_DAY, sc.RETIRE_PER_WEEK = 10, 10
sc.retire_idle_skills()
expect(len(sc._jload(sc.REGISTRY_FILE, {})) == sc.RETIRE_MIN_ACTIVE, "T11 never below 27 active skills")
sc.RETIRE_PER_DAY, sc.RETIRE_PER_WEEK = 2, 4
retired_full = {r["full_name"] for r in sc._jload(sc.P5_STATE, {})["retired"]}
plain_search = sc._search_domain_before_f1
some = sorted(retired_full)[0]
sc._search_domain_before_f1 = lambda d, per_query=15: {some: {"full_name": some}, "new/repo": {"full_name": "new/repo"}}
expect(list(sc.search_domain("diagrams")) == ["new/repo"], "T12 scouting skips a skill retired in the last 30 days")
st = sc._jload(sc.P5_STATE, {})
for x in st["retired"]:
    x["ts"] = ago(31)
sc._jsave(sc.P5_STATE, st)
expect(some in sc.search_domain("diagrams"), "T12 after 30 days it may come back")
sc._search_domain_before_f1 = plain_search
names_p = [x[0] for x in sc.RUN_PIPELINE]
expect(names_p.index("retire") == names_p.index("upkeep") + 1, "T13 the retire step runs right after upkeep")
sc._jsave(sc.REGISTRY_FILE, reg0); sc._jsave(sc.ARCHIVE_FILE, arch0)
sc._skill_saved = plain_saved
expect(plain_saved(names[0]) is not None, f"T13 the saved date is read from SKILL.md: {plain_saved(names[0])}")

# ======================================== F1.3 themes and areas ========================================
inv = sc.project_inventory()
mods = {}
for t in inv:
    mods.setdefault(t["skill"], t["module"])
S = sorted(mods)
def tools(*idx):
    return [{"skill": S[i], "module": mods[S[i]]} for i in idx]
PIPE = [("Pipeline Diff Auditor", "Audit deployment pipeline diffs"), ("Deployment Pipeline Guard", "Guard deployment pipeline flow"),
        ("Pipeline Failure Triage", "Triage deployment pipeline failures"), ("Release Pipeline Gate", "Gate deployment pipeline releases"),
        ("Pipeline Diff Mapper", "Map pipeline diff to deployment steps")]
hist = [{"id": f"h{i}", "slug": f"proj-h{i}", "title": t, "goal": g, "area": "qa_testing", "status": "finished",
         "created": ago(20 + i), "tools": tools(0, 1), "skills_used": [S[0], S[1]], "milestones": []} for i, (t, g) in enumerate(PIPE)]
sc._jsave(sc.PROJECTS_FILE, hist)
sc._jsave(sc.NEEDS_FILE, [])
over = sc.overused_themes()
expect("pipeline" in over and "deployment" in over and "diagram" not in over, f"T14 overused words over the last 10 projects: {over}")
why = sc.theme_problem({"title": "Pipeline Diff Reporter", "goal": "Report deployment pipeline diffs", "area": "diagrams"})
expect(why and why.startswith("overused themes"), f"T14 a proposal with 2+ overused words is refused: {why}")
why = sc.theme_problem({"title": "API schema change explainer", "goal": "Explain REST schema changes as diagrams", "area": "qa_testing"})
expect(why and why.startswith("area:") and "diagrams" in why, f"T15 a third project in a row in one area is refused, naming the others: {why}")
expect(sc.theme_problem({"title": "API schema change explainer", "goal": "Explain REST schema changes", "area": "diagrams"}) is None,
       "T15 a new theme in another area passes")
T = "import sys\nsys.path.insert(0, 'src')\n"
def proposal(title, goal, area, idx):
    return {"title": title, "goal": goal, "area": area, "tools": tools(*idx), "milestones": [
        {"name": "Core", "goal": "core(text)", "test": T + "from app.core import core\ndef test_core():\n    assert core('a b') == ['a', 'b']\n"},
        {"name": "Report", "goal": "report(text)", "test": T + "from app.core import report\ndef test_report():\n    assert report('a b').startswith('# ')\n"}]}
BAD = proposal("Pipeline Diff Sequence Reporter", "Report deployment pipeline diffs as sequences", "qa_testing", (0, 4))
GOOD = proposal("API Schema Change Explainer", "Explain REST schema changes with entity diagrams", "diagrams", (0, 4))
PROMPTS = []
def fake(prompt, system="", model=None, retries=3):
    if "Propose ONE small but genuinely useful project" in prompt:
        PROMPTS.append(prompt)
        return json.dumps(GOOD if "YOUR LAST PROPOSAL WAS REJECTED" in prompt else BAD)
    return fakellm.fake(prompt, system, model, retries)
sc._llm_unbudgeted = fake
sc._RUN["id"] = "p6a-run-1"
r = sc.propose_project()
p0 = PROMPTS[0] if PROMPTS else ""
expect("OVERUSED THEMES" in p0 and "pipeline" in p0 and "AREAS OF THE LAST 10 PROJECTS" in p0 and "Prefer " in p0,
       "T16 the prompt names the overused themes and the least-used area")
expect(len(PROMPTS) == 2 and "YOUR LAST PROPOSAL WAS REJECTED: " in PROMPTS[1] and ("overused themes" in PROMPTS[1] or "area:" in PROMPTS[1]),
       f"T16 a repeated theme gets one retry, told why ({len(PROMPTS)} prompts)")
new = next((p for p in sc.load_projects() if p["slug"] == r), None)
expect(new is not None and new["title"] == GOOD["title"], f"T16 the retry is started: {r}")
nov = sc._jload(sc.P5_STATE, {}).get("novelty", [])
expect(nov and nov[-1]["kind"] in ("theme", "area"), "T16 the refusal is counted by kind")
sc._jsave(sc.PROJECTS_FILE, hist)
sc._RUN["id"] = "p6a-run-2"
sc._llm_unbudgeted = lambda prompt, system="", model=None, retries=3: json.dumps(BAD) \
    if "Propose ONE small" in prompt else fakellm.fake(prompt, system, model, retries)
r2 = sc.propose_project(force=True)
expect(str(r2).startswith("proj-"), f"T17 force=True skips the theme check: {r2}")

# ======================================== report ========================================
text, _ = sc.build_health_report()
expect("## Phase 6 F1" in text and "Groq this week:" in text and "Skills retired as idle:" in text and "Overused themes now:" in text,
       "T18 the weekly report has the F1 section")
sc.PRIVATE_LOG_DIR.mkdir(parents=True, exist_ok=True)
try:
    sc.build_dashboard()
    dash = sc.DASHBOARD_FILE.read_text()
    expect("Groq today:" in dash and "Skills: " in dash and "Project areas today:" in dash, "T18 the dashboard has the F1 lines")
except Exception as e:
    expect(False, f"T18 dashboard: {type(e).__name__}: {e}")
expect({"retire_idle_skills", "_fallback_retrying", "theme_problem"} <= sc.HEAL_PROTECTED, "T18 the new functions are protected from the healer")

print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
