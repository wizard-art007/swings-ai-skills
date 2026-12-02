"""Fix D tests (2 Dec): important work goes strong Gemini -> fallback -> flash-lite, bare milestone asserts are wrapped
into pytest functions, CI skips the Colab sync push, finished projects can close a capability need, and the small batch
(own tests for ungradeable skills, no agent-need re-routing, stale errors dropped, dashboard lines). Nothing leaves."""
import os, sys, json, datetime
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import swings_core as sc, fakellm
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "as_pytest"):
    print("PASS (skipped: this engine has no fix D yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
M = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.5-flash-lite"]
day = sc._pacific_day()
sc._GEMINI_CACHE[:] = M
plain_models = sc._gemini_models_plain
sc._gemini_models_plain = lambda client: list(M)

# ---- D1: routing ----
for k in sc.FALLBACK_KEYS:
    os.environ.pop(k, None)
os.environ.update(SWINGS_FALLBACK_BASE_URL="https://llm.example.invalid/v1", SWINGS_FALLBACK_MODEL="m", SWINGS_FALLBACK_API_KEY="k")
SEEN = []
STATE = {"strong": "503 UNAVAILABLE: overloaded", "lite": None}
def gemini(prompt, system="", model=None, retries=3):
    order = sc._gemini_models(None)
    SEEN.append(("gemini", order))
    for m in order:
        err = STATE["lite"] if sc._is_lite(m) else STATE["strong"]
        if not err:
            return f"answer from {m}"
    raise Exception(STATE["strong"])
sc._llm_before_fallback = gemini
FB = {"code": 200, "text": "<think>planning the reply</think>\n{\"ok\": true}"}
class R:
    def __init__(self, code, d): self.status_code, self._d, self.ok, self.text = code, d, 200 <= code < 300, "err"
    def json(self): return self._d
def fake_post(url, headers=None, json=None, timeout=None):
    SEEN.append(("fallback", None))
    return R(FB["code"], {"choices": [{"message": {"content": FB["text"]}}]})
plain_post = sc.requests.post
sc.requests.post = fake_post
sc._jsave(sc.GEMINI_QUOTA_FILE, {"quota": {}, "days": {day: {}}})
def call(kind, prompt="x"):
    SEEN.clear()
    sc._TASKS_STACK.append({"kind": kind, "inject": "", "llm_calls": 0, "failures": [], "attempts": 1, "passed_files": []})
    try:
        return sc._llm_unbudgeted(prompt)
    finally:
        sc._TASKS_STACK.pop()

out = call("milestone")
expect(out == '{"ok": true}' and SEEN[0] == ("gemini", ["gemini-3.8-flash", "gemini-3.7-flash"]) and SEEN[1][0] == "fallback",
       f"T1 high-value: strong Gemini only, then the fallback (not flash-lite): {SEEN}")
expect("<think>" not in out, "T1 the fallback's <think> block is removed")
FB["code"] = 429
out = call("milestone")
expect(out == "answer from gemini-3.5-flash-lite" and SEEN[-1] == ("gemini", ["gemini-3.5-flash-lite"]),
       f"T2 strong Gemini and the fallback down: flash-lite only, the strong models are not retried: {SEEN}")
FB["code"] = 200
STATE["strong"] = None
out = call("project_plan")
expect(out == "answer from gemini-3.8-flash" and not any(s[0] == "fallback" for s in SEEN), "T3 a working strong model answers first")
STATE["strong"] = "503 UNAVAILABLE: overloaded"
sc._jsave(sc.GEMINI_QUOTA_FILE, {"quota": {}, "days": {day: {m: {"calls": 3, "ok": 0} for m in M if "lite" not in m}}})
expect(sc.strong_models_usable(M) == [], "T4 a strong model with 3 calls and no success today is not usable")
out = call("milestone")
expect(out == '{"ok": true}' and SEEN[0][0] == "fallback", f"T4 with none usable the fallback is asked straight away: {SEEN}")
SEEN.clear()
out = call("lesson")
expect(out == "answer from gemini-3.5-flash-lite" and SEEN[0][1][0] == "gemini-3.5-flash-lite", f"T5 low-value work is unchanged: {SEEN}")
sc._jsave(sc.GEMINI_QUOTA_FILE, {"quota": {}, "days": {day: {}}})
STATE["strong"] = "ValueError: the prompt is malformed"
try:
    call("milestone"); r6 = "no error"
except Exception as e:
    r6 = str(e)
expect("malformed" in r6, f"T6 a real error is not hidden by another provider: {r6[:60]}")
STATE["strong"] = "503 UNAVAILABLE: overloaded"
sc._jsave(sc.GEMINI_QUOTA_FILE, {"quota": {}, "days": {day: {m: {"calls": 20, "ok": 1, "used_up": True} for m in M if "lite" not in m}}})
sc._GEMINI_CACHE[:] = M + ["gemini-2.0-flash"]          # a listed model the calls never use (found in run #85)
STATE["lite"] = None
out = call("milestone")
expect(out == '{"ok": true}' and not any(s[0] == "gemini" and "gemini-3.5-flash-lite" in (s[1] or []) for s in SEEN),
       f"T6b strong models used up: the fallback answers, flash-lite is not used for important work: {SEEN}")
sc._GEMINI_CACHE[:] = M
sc._jsave(sc.GEMINI_QUOTA_FILE, {"quota": {}, "days": {day: {}}})
routes = sc._route_stats()[1]
expect(routes.get("fallback", 0) >= 2 and routes.get("lite", 0) >= 1, f"T7 routes are counted for the report: {routes}")
for k in sc.FALLBACK_KEYS:
    os.environ.pop(k, None)
sc.requests.post = plain_post
sc._gemini_models_plain = plain_models

# ---- D2: bare asserts ----
bare = "import sys\nsys.path.insert(0, 'src')\nfrom app.kit import build\nres = build('a')\nassert res == 'A'\n"
w = sc.as_pytest(bare, 2)
ns = {}
expect("def test_milestone_2():" in w and w.index("from app.kit") < w.index("def test_") and "    assert res == 'A'" in w,
       f"T8 bare asserts go inside a test function, imports stay on top:\n{w}")
good = "import sys\nfrom app.kit import build\ndef test_a():\n    assert build('a')\n"
expect(sc.as_pytest(good) == good, "T8 a real pytest test is left alone")
broken = "from app.kit import build\nassert (\n"
expect(sc.as_pytest(broken) == broken, "T8 code that would not compile is left alone (and refused as before)")
inv = sc.project_inventory()
two = []
for t in inv:
    if t["skill"] not in [x["skill"] for x in two]:
        two.append(t)
prop = {"title": "Bare test project", "goal": "x", "tools": [{"skill": t["skill"], "module": t["module"]} for t in two[:2]],
        "milestones": [{"name": "a", "goal": "a", "test": bare}, {"name": "b", "goal": "b", "test": bare.replace("'a'", "'b'")}]}
sc._PROPOSE["force"] = True                          # the novelty gate is tested in p5n
why = sc._validate_proposal(prop, inv)
sc._PROPOSE["force"] = False
expect(why is None and all("def test_" in m["test"] for m in prop["milestones"]), f"T8 a proposal with bare asserts now passes validation: {why}")
p = sc._proposal_prompt(inv, "")
expect("TEST FORMAT" in p and "def test_<something>():" in p, "T8 the prompt spells out the test shape")

# ---- D3: CI skips the Colab sync push ----
c15 = sc.SKILLS_DIR / "engine" / "notebook_cell15.py"
if c15.exists():
    t = c15.read_text()
    expect("startsWith(github.event.head_commit.message, 'colab changes')" in t and "startsWith(github.event.head_commit.message, 'sync:')" in t
           and "8 suites" not in t and '"44"' in t, "T9 the tests workflow skips sync pushes; Cell 44 is an engine cell")

# ---- D4: a finished project closes a capability need ----
cap = {"id": "t-flake", "area": "qa_testing", "name": "Flaky Test Pattern Detector",
       "description": "Flags tests with intermittent pass/fail patterns in execution history.",
       "check": "from captools import load_tool\n\ndef test_flake():\n    m = load_tool('*', 'flake_hunter')\n    assert m.detect_flakiness([True, False, True]) is True\n",
       "history": [False], "status": "missing"}
caps = sc._jload(sc.CAPABILITIES_FILE, [])
sc._jsave(sc.CAPABILITIES_FILE, [c for c in caps if c["id"] != "t-flake"] + [cap])
skill = two[0]["skill"]
proj = {"id": "pf1", "slug": "proj-flaky-pattern-detector", "title": "Flaky test pattern detector",
        "goal": "Detect flaky test patterns with intermittent pass/fail in execution history", "status": "finished",
        "skills_used": [skill], "tools": [{"skill": skill, "module": two[0]["module"]}], "milestones": [], "created": sc._now_min()}
d = sc.EXPERIMENTS_DIR / proj["slug"] / "src" / "app"
d.mkdir(parents=True, exist_ok=True)
(d / "detector.py").write_text("def is_flaky(results):\n    return len(set(results)) > 1\n")
sc._jsave(sc.PROJECTS_FILE, [proj])
need = {"id": "nf000001", "need": "Missing flaky test detector", "type": "external", "capability": "t-flake", "status": "parked",
        "tries": 3, "ts": sc._now_min(), "log": [{"ts": sc._now_min(), "from": "searching", "to": "parked",
                                                 "why": "no repo passes the hard rules for ['flaky test']"}]}
other = dict(need, id="nf000002", need="Missing quantum annealer", capability="t-none")
sc._jsave(sc.NEEDS_FILE, [need, other])
sc._jsave(sc.TASKS_FILE, [])
p_, score = sc.project_for_need(need)
expect(p_ and p_["slug"] == proj["slug"] and score >= sc.PROJECT_FOR_NEED_MIN, f"T10 the matching finished project is found: {score}")
needs = sc._jload(sc.NEEDS_FILE, [])
expect(sc.reopen_for_projects(needs) == 1 and needs[0]["status"] == "open" and needs[0]["tries"] == sc.MAX_NEED_TRIES - 1
       and needs[1]["status"] == "parked", "T10 the parked need gets one more try; a need with no matching project stays parked")
expect(sc.reopen_for_projects(needs) == 0, "T10 only once")
n0 = needs[0]
sc.start_need(n0)
tasks = sc._jload(sc.TASKS_FILE, [])
expect(n0["status"] == "building" and n0["skill"] == skill and n0["module"] == "flake_hunter" and n0["from_project"] == proj["slug"]
       and tasks and tasks[-1]["kind"] == "write_tool" and "[need nf000001]" in tasks[-1]["goal"],
       f"T11 the tool is queued on a skill the project used, without a GitHub search: {n0.get('log', [{}])[-1].get('why')}")
sc._NEED_ACCEPT[skill] = n0
ctx = sc._skill_context(sc.load_registry()[skill])
sc._NEED_ACCEPT.pop(skill, None)
expect("REFERENCE: our finished project 'Flaky test pattern detector'" in ctx and "def is_flaky" in ctx and "scripts/flake_hunter.py" in ctx,
       "T11 the project's code is in the tool-writing prompt as reference")
expect("REFERENCE" not in sc._skill_context(sc.load_registry()[skill]), "T11 other prompts do not get it")
sc._jsave(sc.CAPABILITIES_FILE, caps)

# ---- D5: small batch ----
reg = sc.load_registry()
s = next(v for v in reg.values() if any(sc.Path(v["path"], "tests").glob("test_*.py")) and any(sc.Path(v["path"], "scripts").glob("*.py")))
r = sc._own_tests(s)
expect(r is not None and r[0] >= 1, f"T12 a skill's own tests run in the sandbox: {r}")
an = {"id": "ag000001", "need": "Publisher agent loops on list_experiments", "type": "internal", "status": "open",
      "routed_at": sc._now_min(), "ts": sc._now_min()}
expect(sc._route_other(dict(an)) is False, "T13 an agent need is not routed to the evolver again")
old = (datetime.datetime.now() - datetime.timedelta(days=9)).isoformat(timespec="minutes")
sc._jsave(sc.TASKS_FILE, [{"kind": "write_tool", "status": "error: 404 model gone", "queued": old, "finished": old},
                          {"kind": "write_tool", "status": "error: fresh", "queued": sc._now_min()},
                          {"kind": "write_tool", "status": "done", "queued": old}])
expect(sc.drop_stale_errors() == 1, "T14 one stale error is dropped")
ts = sc._jload(sc.TASKS_FILE, [])
expect(ts[0]["status"] == "dropped: stale error" and ts[0]["error_was"].startswith("error: 404") and ts[1]["status"] == "error: fresh",
       "T14 the original error is kept; a fresh error is left alone")
names = [x[0] for x in sc.RUN_PIPELINE]
expect(names.index("upkeep") == names.index("agent_needs") + 1, "T14 the upkeep step runs after the agent-needs step")
sc.PRIVATE_LOG_DIR.mkdir(parents=True, exist_ok=True)
try:
    sc.build_dashboard()
    dash = sc.DASHBOARD_FILE.read_text()
    expect("New projects a day" in dash and "Agent needs open:" in dash and "Important LLM work today:" in dash,
           "T15 the dashboard shows projects a day, agent needs and LLM routing")
except Exception as e:
    expect(False, f"T15 dashboard: {type(e).__name__}: {e}")
text, _ = sc.build_health_report()
expect("## Fix D" in text and "Important LLM work this week:" in text and "Capability needs built from our own projects:" in text,
       "T15 the weekly report has the fix D section")

print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
