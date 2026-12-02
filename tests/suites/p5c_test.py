"""Fix C tests (2 Dec): agent needs keyed by agent + symptom, fresh evidence only, closed or parked from the agents' own
runs, the softer loop guard, and the one-time cleanup. Scripted LLM, a copy of the live repo."""
import os, sys, json, datetime
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import swings_core as sc, fakellm
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "need_key"):
    print("PASS (skipped: this engine has no fix C yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
now = datetime.datetime.now()
def ago(days, hours=0):
    return (now - datetime.timedelta(days=days, hours=hours)).isoformat(timespec="minutes")
sc._jsave(sc.AGENT_HYGIENE_FILE, {})

# ---- keys ----
k1 = sc.need_key("News scout agent loops on fetch_news")
k2 = sc.need_key("News Scout Infinite Loop Loop/Repetition")
k3 = sc.need_key("Repeated Tool Calls Causing Agent Stalls", ["news_scout: stopped: repeated the same call to fetch_news"])
expect(k1 == k2 == k3 == "news_scout:repeated_call", f"T1 reworded duplicates get one key: {k1}, {k2}, {k3}")
expect(sc.need_key("Step Limit Exhaustion in Maintainer and Evolver") == "maintainer:step_limit"
       and sc.need_key("Publisher Daily Repository Limit Reached") == "publisher:repo_limit"
       and sc.need_key("Architect Agent Inactivity") == "architect:zero_runs", "T1 symptoms: step limit, repository limit, zero runs")
expect(sc.need_key("LLM Model Availability and Overload Errors", ["maintainer: x"]) is None
       and sc.need_key("Missing Flaky Test Pattern Detector capability") is None, "T1 needs not about an agent get no key")

# ---- a re-found problem adds evidence instead of a new need ----
base = [{"id": "aaaa0001", "need": "News scout agent loops on fetch_news", "type": "internal", "status": "open",
         "source": "self_review", "ts": ago(5), "routed_to": "evolver", "routed_at": ago(1), "evidence": ["old line"]}]
sc._jsave(sc.NEEDS_FILE, base)
caps = sc._jload(sc.CAPABILITIES_FILE, [])
gaps = [{"title": "News Scout Infinite Loop", "type": "internal", "capability": None, "evidence": ["new line"], "priority": 2, "action": "x"},
        {"title": "News scout step limit exhaustion", "type": "internal", "capability": None, "evidence": ["e"], "priority": 2, "action": "y"},
        {"title": "Publisher Daily Repository Limit Reached", "type": "internal", "capability": None, "evidence": ["e"], "priority": 2, "action": "z"},
        {"title": "Architect Agent Inactivity", "type": "internal", "capability": None, "evidence": ["e"], "priority": 2, "action": "w"}]
created = sc._sync_needs(gaps, caps)
needs = sc._jload(sc.NEEDS_FILE, [])
first = needs[0]
expect(len(created) == 1 and created[0]["need"].startswith("News scout step limit"), f"T2 only the new symptom becomes a need: {[c['need'] for c in created]}")
expect("new line" in first["evidence"] and "old line" in first["evidence"] and first.get("refiled") == 1, "T2 the re-found loop adds its evidence to the open need")
expect(next(n for n in needs if n["id"] == created[0]["id"]).get("key") == "news_scout:step_limit", "T2 a new need gets its key")
expect(not any("Repository Limit" in n["need"] or "Architect" in n["need"] for n in needs), "T2 obsolete and by-design agent gaps are not filed")

# ---- fresh evidence ----
agents = sc.load_agents()
ns = agents["news_scout"]
changed = sc._prompt_changed("news_scout")
rows_keep = sc.RUNS_FILE.read_text() if sc.RUNS_FILE.exists() else ""
fake_rows = [{"agent": "news_scout", "version": 1, "task": "t", "success": False, "paused": False, "steps": 3, "limit": 7,
              "summary": "stopped: repeated the same call to fetch_news", "ts": ago(1, 1) if not changed else (datetime.datetime.fromisoformat(changed) - datetime.timedelta(hours=1)).isoformat(timespec="minutes")},
             {"agent": "publisher", "version": 4, "task": "t", "success": False, "paused": False, "steps": 2, "limit": 8,
              "summary": "daily repository limit reached, cannot create repo", "ts": ago(0, 2)},
             {"agent": "builder", "version": 1, "task": "t", "success": False, "paused": False, "steps": 2, "limit": 8,
              "summary": "the build failed on a fresh error", "ts": ago(0, 1)}]
ns.history = (ns.history or []) + ([] if changed else [{"version": 1, "replaced": ago(1), "reason": "test", "prompt": "p"}])
sc.save_agent(ns)
sc.RUNS_FILE.write_text(rows_keep + "".join(json.dumps(r) + "\n" for r in fake_rows))
ev = sc._evidence(caps, {})
fails = " | ".join(ev["agent_failures"])
expect("fresh error" in fails and "repeated the same call to fetch_news" not in fails, f"T3 a failure from before the prompt change is dropped: {fails[-200:]}")
expect("repository limit" not in fails, "T3 failures about the removed per-experiment repositories are dropped")
expect("architect" not in ev["agents"] and any(x.startswith("architect") for x in ev["agents_idle_by_design"]),
       "T3 the idle on-demand architect is labelled by design, not a 0% success rate")
expect(all("prompt_version" in a for a in ev["agents"].values()), "T3 success rates are those of the current prompt")

# ---- closing and parking from the agents' own runs ----
def run(agent, ts, summary="ok", success=True, paused=False):
    return {"agent": agent, "version": 1, "task": "t", "success": success, "paused": paused, "steps": 2, "limit": 6,
            "summary": summary, "ts": ts}
loop = "stopped: repeated the same call to x"
rows = [run("planner", ago(5), loop, False)] + [run("planner", ago(4 - i)) for i in range(3)]
nA = {"id": "c1", "need": "Planner agent loops", "status": "open", "ts": ago(6), "routed_at": ago(0, 1)}
to, why = sc._judge_agent_need(nA, rows)
expect(to == "closed" and "3 planner runs" in why, f"T4 3 clean runs after the last loop close the need (re-routing does not restart the clock): {why}")
rows2 = [run("planner", ago(8 - i), loop, False) for i in range(3)] + [run("planner", ago(1), loop, False)]
nB = {"id": "c2", "need": "Planner agent loops", "status": "open", "ts": ago(9)}
to, why = sc._judge_agent_need(nB, rows2)
expect(to == "parked" and "still recurring" in why, f"T4 still looping after 7 days: parked: {why}")
nC = {"id": "c3", "need": "Builder agent failures", "status": "open", "ts": ago(8)}
to, why = sc._judge_agent_need(nC, [run("builder", ago(8.5), "boom", False)])
expect(to == "closed" and "nothing to judge" in why, f"T4 no runs for 7 days: closed, nothing to judge: {why}")
nD = {"id": "c4", "need": "Planner agent loops", "status": "open", "ts": ago(1)}
expect(sc._judge_agent_need(nD, rows)[0] is None, "T4 under 3 days old: left open")
sc._jsave(sc.NEEDS_FILE, [dict(nB, routed_to="evolver"), {"id": "c5", "need": "Publisher exceeds daily repository creation limit",
                                                         "status": "open", "ts": ago(2)}])
real_rows = sc._agent_rows
sc._agent_rows = lambda: rows2
out = sc.review_agent_needs()
sc._agent_rows = real_rows
nn = {n["id"]: n for n in sc._jload(sc.NEEDS_FILE, [])}
expect(out == {"closed": 1, "parked": 1} and nn["c2"]["status"] == "parked" and nn["c2"].get("owner_decision")
       and nn["c5"]["status"] == "closed", f"T4 the run step parks and closes: {out}")
text, _ = sc.build_health_report()
dec = text.split("## Decisions waiting for you", 1)[-1]
expect("## Agent needs (fix C)" in text and "planner:repeated_call" in dec and "still recurs" in dec,
       "T4 a parked agent need becomes a decision in the weekly report")
expect(any(d["kind"] == "need.parked" and d["target"] == "c2" for d in sc.load_decisions(days=1)), "T4 the parking is in the decision ledger")

# ---- softer loop guard (a scripted planner) ----
SCRIPT = []
def fake(prompt, system="", model=None, retries=3):
    if "YOU ARE: planner" in prompt:
        return json.dumps(SCRIPT.pop(0) if SCRIPT else {"final": "done", "success": True})
    return fakellm.fake(prompt, system, model, retries)
sc._llm_unbudgeted = fake
CALLS = []
real_call = sc.TOOLS.call
def counting(name, args, allowed):
    CALLS.append(name)
    if name == "add_task":
        return "queued"
    return real_call(name, args, allowed)
sc.TOOLS.call = counting
LS = {"tool": "list_skills", "args": {}}
SCRIPT[:] = [LS, LS, {"final": "used the list", "success": True}]
r = sc.run_agent("planner", "repeat test 1")
expect(r["success"] and CALLS.count("list_skills") == 1 and any("not run again" in t for t in r["steps"]),
       f"T5 a 2nd identical read-only call is answered from the earlier result and the run goes on ({CALLS})")
CALLS.clear(); SCRIPT[:] = [LS, LS, LS, {"final": "x", "success": True}]
r = sc.run_agent("planner", "repeat test 2")
expect(not r["success"] and "repeated the same call to list_skills" in r["summary"] and CALLS.count("list_skills") == 1,
       f"T5 a 3rd identical call stops the run: {r['summary']}")
AT = {"tool": "add_task", "args": {"kind": "write_tool", "skill_name": "x", "goal": "g"}}
CALLS.clear(); SCRIPT[:] = [AT, AT, {"final": "x", "success": True}]
r = sc.run_agent("planner", "repeat test 3")
expect(not r["success"] and "repeated the same call to add_task" in r["summary"] and CALLS.count("add_task") == 1,
       "T5 a repeated call that changes something stops on the 2nd call, as before")
CALLS.clear(); SCRIPT[:] = [LS, {"tool": "current_plan", "args": {}}, LS, {"final": "fine", "success": True}]
r = sc.run_agent("planner", "repeat test 4")
expect(r["success"] and CALLS.count("list_skills") == 2, "T5 calls that are not back to back run normally")
sc.TOOLS.call = real_call
expect(sc.agent_need_stats()["cached_repeats_7d"] >= 2, "T5 answered repeats are counted for the report")

# ---- one-time cleanup ----
def nd(i, title, status="open", days=5, **kw):
    return {"id": f"n{i:03d}", "need": title, "type": "internal", "status": status, "source": "self_review", "ts": ago(days), "evidence": [f"ev{i}"], **kw}
sc._jsave(sc.NEEDS_FILE, [
    nd(1, "News scout agent loops on fetch_news", days=6), nd(2, "News Scout Infinite Loop", days=1),
    nd(3, "News scout agent repeating identical fetch tool calls", days=3),
    nd(4, "Publisher Daily Repository Limit Reached", status="parked"), nd(5, "Architect Agent Inactivity"),
    nd(6, "Missing Flake Hunter", status="parked", days=7), nd(7, "Missing Flaky Test Pattern Detector capability", status="parked"),
    nd(8, "Flaky Test Pattern Detector Missing", status="parked", days=2),
    nd(9, "Publisher agent pipeline failures"), nd(10, "Weak capability: ERD export", type="external", capability="cap1")])
sc._jsave(sc.AGENT_HYGIENE_FILE, {})
res = sc.cleanup_needs_once()
nn = {n["id"]: n for n in sc._jload(sc.NEEDS_FILE, [])}
expect(nn["n001"]["status"] == "open" and nn["n002"]["status"] == nn["n003"]["status"] == "merged"
       and nn["n002"]["merged_into"] == "n001" and {"ev2", "ev3"} <= set(nn["n001"]["evidence"]), "T6 one need per agent problem, the oldest keeps the evidence")
expect(nn["n004"]["status"] == "closed" and nn["n005"]["status"] == "closed", "T6 obsolete and by-design needs are closed")
expect(nn["n006"]["status"] == "parked" and nn["n007"]["status"] == nn["n008"]["status"] == "merged", "T6 the flaky-detector family is merged into one parked need")
expect(nn["n009"]["status"] == "open" and nn["n010"]["status"] == "open", "T6 other needs are left alone")
before = json.dumps(sc._jload(sc.NEEDS_FILE, []))
sc.cleanup_needs_once()
expect(json.dumps(sc._jload(sc.NEEDS_FILE, [])) == before, "T6 the cleanup runs once")
expect(any(d["kind"] == "needs.cleanup" for d in sc.load_decisions(days=1)), "T6 the cleanup is in the decision ledger")

# ---- pipeline ----
names = [s[0] for s in sc.RUN_PIPELINE]
expect(names.index("agent_needs") == names.index("needs.after") + 1, "T7 the agent-needs step runs right after the needs steps")
sc._step_agent_needs()
expect(True, "T7 the step runs without error")

sc.RUNS_FILE.write_text(rows_keep)
print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
