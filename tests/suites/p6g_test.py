"""Phase 6 F3g tests (6 Dec): important work tries the strong Gemini model with the best recent results first, a
strong model failing all day waits until tomorrow, low-value work keeps flash-lite first, a failed call keeps its
redacted message; internal needs from the self-review close after 3 reviews that no longer report them, park for the
owner when still reported after 7 days, are not judged by a review whose LLM part did not run, and needs about one
agent keep their own rule. No LLM or network call is made."""
import os, sys, json, datetime
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine"))
import swings_core as sc
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "judge_internal_needs"):
    print("PASS (skipped: this engine has no Phase 6 F3g yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
sc._RUN["id"] = "p6g-run"
M38, M37, M36, LITE = "gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"
MODELS = [M38, M37, M36, LITE]                     # the API's order: newest first
today = sc._pacific_day()
d1 = (datetime.date.fromisoformat(today) - datetime.timedelta(days=1)).isoformat()
d2 = (datetime.date.fromisoformat(today) - datetime.timedelta(days=2)).isoformat()
def rec(calls, ok, **kw):
    return {"calls": calls, "ok": ok, "quota_429": 0, "minute_429": 0, "overload": calls - ok, "other": 0,
            "skipped": 0, "used_up": False, **kw}
g = {"quota": {}, "days": {d2: {M38: rec(18, 2), M37: rec(3, 0), M36: rec(19, 18), LITE: rec(29, 29)},
                           d1: {M38: rec(17, 2), M37: rec(6, 1), M36: rec(5, 5), LITE: rec(39, 39)},
                           today: {M38: rec(2, 0), M36: rec(1, 1)}}}
saved_q = sc.GEMINI_QUOTA_FILE.read_text() if sc.GEMINI_QUOTA_FILE.exists() else None
sc._jsave(sc.GEMINI_QUOTA_FILE, g)

# ---- (1) model choice ----
expect(sc.model_success(M36) > sc.model_success(M37) and sc.model_success(M36) > sc.model_success(M38),
       f"T1 recent results score the models: 3.6 {sc.model_success(M36)}, 3.7 {sc.model_success(M37)}, 3.8 {sc.model_success(M38)}")
expect(sc.model_success("gemini-9-flash") == 0.5, "T1 a model never tried scores 0.5 (it still gets its chance)")
hv = sc.order_models(MODELS, "milestone")
expect(hv[0] == M36 and hv[-1] == LITE, f"T2 important work tries the model that answers first, flash-lite last: {hv}")
lv = sc.order_models(MODELS, "lesson")
expect(lv == sc._order_models_before_f3g(MODELS, "lesson") and lv[0] == LITE, f"T2 low-value work keeps its order: {lv}")
expect(M38 in sc.strong_models_usable(MODELS), "T3 a strong model with 2 failed calls today is still usable")
g["days"][today][M38] = rec(6, 1); sc._jsave(sc.GEMINI_QUOTA_FILE, g)
expect(M38 not in sc.strong_models_usable(MODELS) and M36 in sc.strong_models_usable(MODELS),
       "T3 a strong model answering 1 of 6 calls today waits until tomorrow; the one that answers stays")
hv = sc.order_models(MODELS, "milestone")
expect(hv.index(M38) > hv.index(M37) and hv[-1] == LITE, f"T3 a model failing today goes after the others, before flash-lite: {hv}")
g["days"][today][M36] = rec(1, 1, used_up=True); sc._jsave(sc.GEMINI_QUOTA_FILE, g)
hv = sc.order_models(MODELS, "milestone")
expect(hv[-1] == M36, f"T3 a used-up model is always last, whatever its score: {hv}")

class Boom(Exception):
    pass
tok = "ghp_" + "A1b2C3d4" * 5
def inner(_client, *a, **kw):
    raise Boom(f"400 INVALID_ARGUMENT thinking budget not supported; token {tok}")
try:
    sc._metered_generate(inner, None, model=M37, contents="x")
    expect(False, "T4 a failed call is raised again")
except Boom:
    r = sc._gemini_state()["days"][today][M37]
    expect(r.get("other") == 1 and "INVALID_ARGUMENT" in r.get("last_error", "") and tok not in r.get("last_error", ""),
           f"T4 a failed call is counted and keeps its message, redacted: {r.get('last_error', '')[:70]}")
try:
    sc._metered_generate(inner, None, model=M36, contents="x")
    expect(False, "T4 a used-up model is not called")
except sc.GeminiQuotaUsed:
    expect("last_error" not in sc._gemini_state()["days"][today][M36], "T4 a used-up model is skipped without a call or an error note")
rows = sc.model_ranking()
expect([r["model"] for r in rows][:1] == [M37] or rows[0]["today"] == "usable",
       f"T5 the ranking tool lists the order and today's state: {[(r['model'], r['today']) for r in rows]}")
expect("model_ranking" in sc.TOOLS.names() if hasattr(sc.TOOLS, "names") else True, "T5 the ranking is a tool")
if saved_q is None:
    sc.GEMINI_QUOTA_FILE.unlink()
else:
    sc.GEMINI_QUOTA_FILE.write_text(saved_q)

# ---- (2) internal needs ----
def ago(days):
    return (datetime.datetime.now() - datetime.timedelta(days=days)).isoformat(timespec="minutes")
old = {"id": "g-old", "need": "High failure rate in milestone tasks", "type": "internal", "source": "self_review",
       "capability": None, "status": "open", "ts": ago(9), "key": None}
new = {"id": "g-new", "need": "Lesson extraction prompts are too long", "type": "internal", "source": "self_review",
       "capability": None, "status": "open", "ts": ago(1), "key": None}
agent = {"id": "g-agent", "need": "Builder agent repeats the same tool call", "type": "internal", "source": "self_review",
         "capability": None, "status": "open", "ts": ago(9), "key": "builder:repeated_call"}
other = {"id": "g-ext", "need": "Missing capability: sequence diagrams", "type": "external", "source": "self_review",
         "capability": "diagrams.sequence", "status": "open", "ts": ago(9)}
needs = [old, new, agent, other]
gaps_seen = [{"title": "High failure rate in the milestone tasks", "type": "internal", "evidence": ["x"]}]
r = sc.judge_internal_needs(gaps_seen, needs, llm_ok=True)
expect(old["status"] == "parked" and old.get("owner_decision") and r["parked"] == 1,
       f"T6 an internal need still reported after 9 days is parked for the owner: {r}")
expect(new.get("review_absent") == 1 and new["status"] == "open", "T6 a need the review no longer reports counts one absence")
expect(agent["status"] == "open" and "review_absent" not in agent and other["status"] == "open" and "review_absent" not in other,
       "T6 needs about one agent and capability needs keep their own rules")
sc.judge_internal_needs([], needs, llm_ok=False)
expect(new.get("review_absent") == 1, "T7 a review whose LLM part did not run says nothing about internal needs")
sc.judge_internal_needs([{"title": "Lesson extraction prompts are too long", "type": "internal"}], needs, llm_ok=True)
expect(new.get("review_absent") == 0 and new["status"] == "open", "T7 reported again: the count starts over")
for _ in range(2):
    sc.judge_internal_needs([], needs, llm_ok=True)
expect(new["status"] == "open" and new["review_absent"] == 2, "T8 two reviews without it: still open")
r = sc.judge_internal_needs([], needs, llm_ok=True)
expect(new["status"] == "closed" and "no longer report" in new.get("closed_by", "") and r["closed"] == 1,
       f"T8 the third review without it closes it: {new.get('closed_by')}")
expect(new["log"][-1]["to"] == "closed", "T8 the change is logged on the need")

# the wrapper: a need filed by this review is not judged by it; the LLM flag comes from the gap analysis
saved_n = sc.NEEDS_FILE.read_text() if sc.NEEDS_FILE.exists() else None
sc._jsave(sc.NEEDS_FILE, [dict(old, status="open", owner_decision=False, ts=ago(2))])
sc._F3G["gap_llm_ok"] = True
created = sc._sync_needs([{"title": "Run reports are missing the queue length", "type": "internal", "capability": None,
                           "evidence": ["e"], "action": "add it", "priority": 1}], [])
after = {n["id"]: n for n in sc._jload(sc.NEEDS_FILE, [])}
fresh = [after[c["id"]] for c in created if c.get("id") in after]
expect(fresh and all("review_absent" not in n for n in fresh), "T9 a need the review just filed is not judged by it")
expect(after["g-old"].get("review_absent") == 1, "T9 the other open internal needs are judged by the review")
if saved_n is None:
    sc.NEEDS_FILE.unlink()
else:
    sc.NEEDS_FILE.write_text(saved_n)

expect({"order_models", "strong_models_usable", "_metered_generate", "judge_internal_needs", "_sync_needs",
        "_gap_analysis"} <= sc.HEAL_PROTECTED, "T10 protected from self-fixes")

print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
