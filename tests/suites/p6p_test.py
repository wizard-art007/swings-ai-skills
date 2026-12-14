"""Phase 6 F3i tests (6 Dec): the fallback is a pool of models: the configured model plus more on the same provider
(the other large Groq model by default, or a list), plus an optional second provider; a per-minute 429 cools one
model and the next answers at once; a daily 429 or a retired model ends that model for the day; the day is out only
when every model is; members are tried by their results; keys never reach the usage file. Requests are faked."""
import os, sys, json, time
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine"))
import swings_core as sc
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "fallback_pool"):
    print("PASS (skipped: this engine has no Phase 6 F3i yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
sc._RUN["id"] = "p6p-run"
KEY = "gsk_" + "p6ptestkey" * 4
for k in ("SWINGS_FALLBACK_MODELS", "SWINGS_FALLBACK2_BASE_URL", "SWINGS_FALLBACK2_API_KEY", "SWINGS_FALLBACK2_MODEL"):
    os.environ.pop(k, None)
os.environ.update(SWINGS_FALLBACK_BASE_URL="https://api.groq.com/openai/v1", SWINGS_FALLBACK_API_KEY=KEY,
                  SWINGS_FALLBACK_MODEL="qwen/qwen3.8-27b")
Q, G = "api.groq.com:qwen/qwen3.8-27b", "api.groq.com:openai/gpt-oss-120b"

ids = [m["id"] for m in sc.fallback_pool()]
expect(ids == [Q, G], f"T1 on Groq the other large free model joins the configured one: {ids}")
os.environ["SWINGS_FALLBACK_MODELS"] = "openai/gpt-oss-20b, qwen/qwen3.8-27b"
ids = [m["id"] for m in sc.fallback_pool()]
expect(ids == [Q, "api.groq.com:openai/gpt-oss-20b"], f"T1 a model list replaces the default; no duplicates: {ids}")
os.environ.update(SWINGS_FALLBACK2_BASE_URL="https://openrouter.ai/api/v1", SWINGS_FALLBACK2_API_KEY="sk-or-" + "x" * 20,
                  SWINGS_FALLBACK2_MODEL="some/model:free")
ids = [m["id"] for m in sc.fallback_pool()]
expect(ids[-1] == "openrouter.ai:some/model:free" and len(ids) == 3, f"T1 an optional second provider joins: {ids}")
for k in ("SWINGS_FALLBACK_MODELS", "SWINGS_FALLBACK2_BASE_URL", "SWINGS_FALLBACK2_API_KEY", "SWINGS_FALLBACK2_MODEL"):
    os.environ.pop(k, None)

class R:
    def __init__(self, code, text="", body=None, headers=None):
        self.status_code, self.text, self._body, self.headers = code, text, body, headers or {}
        self.ok = code < 400
    def json(self):
        return self._body
def answer(t):
    return R(200, "{}", {"choices": [{"message": {"content": t}}]})
script, asked = {}, []
def fake_post(url, headers=None, json=None, timeout=None, **kw):
    asked.append(json["model"])
    todo = script.get(json["model"]) or [answer(f"from {json['model']}")]
    return todo.pop(0) if len(todo) > 1 else todo[0]
real_post = sc.requests.post
sc.requests.post = fake_post
def reset():
    sc._jsave(sc.FALLBACK_USAGE_FILE, {}); script.clear(); asked.clear()
try:
    reset()
    script["qwen/qwen3.8-27b"] = [R(429, "Rate limit reached ... (TPM): try again in 25s", headers={"retry-after": "25"})]
    out = sc._fallback_once("hello")
    day = sc._fallback_today()[1]
    expect(out == "from openai/gpt-oss-120b" and asked == ["qwen/qwen3.8-27b", "openai/gpt-oss-120b"],
           f"T2 a per-minute 429 on one model: the next answers at once: {asked}")
    expect(day["members"][Q]["rate_minute"] == 1 and day["members"][Q]["cool_until"] > time.time() + 20
           and day["rate_minute"] == 1 and day["calls"] == 2 and day["ok"] == 1, "T2 the totals and the cooling model are recorded")
    asked.clear()
    sc._fallback_once("again")
    expect(asked == ["openai/gpt-oss-120b"], f"T3 a cooling model is not asked: {asked}")
    script["openai/gpt-oss-120b"] = [R(429, "try again in 12s", headers={"retry-after": "12"})]
    asked.clear()
    try:
        sc._fallback_once("third")
        expect(False, "T4 all members cooling raises a per-minute 429")
    except sc.FallbackRateLimited as e:
        expect(e.kind == "minute" and e.wait is not None and 5 < e.wait <= 25 and asked == ["openai/gpt-oss-120b"],
               f"T4 every model cooling: a per-minute 429 with the shortest wait ({e.wait:.0f}s), for the retry")
    expect(sc.fallback_ready(), "T4 cooling is not out for the day")

    reset()
    script["qwen/qwen3.8-27b"] = [R(429, "Rate limit reached on requests per day (RPD)")]
    out = sc._fallback_once("hello")
    day = sc._fallback_today()[1]
    expect(out == "from openai/gpt-oss-120b" and day["members"][Q]["used_up"] and not day.get("used_up"),
           "T5 a daily 429 ends that model for the day; the pool goes on")
    script["openai/gpt-oss-120b"] = [R(429, "Rate limit reached on tokens per day (TPD)")]
    try:
        sc._fallback_once("again")
        expect(False, "T5 every model out raises")
    except sc.FallbackRateLimited as e:
        expect(e.kind == "daily" and sc._fallback_today()[1].get("used_up") and not sc.fallback_ready(),
               "T5 every model out for the day: the fallback is out for the day")

    reset()
    script["qwen/qwen3.8-27b"] = [R(404, '{"error": {"message": "The model `qwen/qwen3.8-27b` does not exist"}}')]
    out = sc._fallback_once("hello")
    expect(out == "from openai/gpt-oss-120b" and sc._fallback_today()[1]["members"][Q]["used_up"],
           "T6 a retired model is out for the day and the next answers")
    reset()
    script["qwen/qwen3.8-27b"] = [R(413, "Request too large for model on tokens per minute (TPM): Limit 8000, Requested 9100")]
    out = sc._fallback_once("a long prompt")
    expect(out == "from openai/gpt-oss-120b" and not sc._fallback_today()[1]["members"][Q]["used_up"],
           "T6 a prompt too large for one model goes to the next (that model stays in)")
    reset()
    script["qwen/qwen3.8-27b"] = [R(400, '{"error": {"message": "Please reduce the length of the messages"}}')]
    try:
        sc._fallback_once("bad request")
        expect(False, "T6 a real request error is raised")
    except RuntimeError as e:
        expect("refused the call" in str(e) and not isinstance(e, sc.FallbackRateLimited),
               "T6 a real request error is not hidden behind another model")

    reset()
    u = {"2000-01-01": {"members": {Q: {"calls": 10, "ok": 1}, G: {"calls": 10, "ok": 10}}}}
    sc._jsave(sc.FALLBACK_USAGE_FILE, u)
    sc._fallback_once("ordered")
    expect(asked == ["openai/gpt-oss-120b"], f"T7 the member with the better results is asked first: {asked}")
    st = sc.pool_status()
    expect([r["member"] for r in st] == [Q, G] and st[1]["today"] == "1/1", f"T7 the pool status: {st}")
    raw = sc.FALLBACK_USAGE_FILE.read_text()
    expect(KEY not in raw and KEY not in json.dumps(st), "T8 the key never reaches the usage file or the status")
    d = sc._fallback_today()
    d[1]["calls"] = sc.FALLBACK_MAX_PER_DAY + 5
    sc._jsave(sc.FALLBACK_USAGE_FILE, d[0])
    expect(sc.fallback_ready(), "T8 our own daily cap counts per member (2 members: twice the cap)")

    # ---- the second provider is overflow (OpenRouter, 6 Dec) ----
    os.environ.update(SWINGS_FALLBACK2_BASE_URL="https://openrouter.ai/api/v1", SWINGS_FALLBACK2_API_KEY="sk-or-v1-" + "y" * 30,
                      SWINGS_FALLBACK2_MODEL="nvidia/big:free, openai/paid-model ,google/small:free")
    O1, O2 = "openrouter.ai:nvidia/big:free", "openrouter.ai:google/small:free"
    pool = sc.fallback_pool()
    expect([m["id"] for m in pool] == [Q, G, O1, O2] and [m["tier"] for m in pool] == [1, 1, 2, 2],
           f"T10 a comma list of free models joins as tier 2; a paid model is left out: {[m['id'] for m in pool]}")
    os.environ["SWINGS_FALLBACK2_ALLOW_PAID"] = "true"
    expect("openrouter.ai:openai/paid-model" in [m["id"] for m in sc.fallback_pool()], "T10 paid models only when allowed")
    os.environ.pop("SWINGS_FALLBACK2_ALLOW_PAID")
    reset()
    u = {"2000-01-01": {"members": {O1: {"calls": 10, "ok": 10}, Q: {"calls": 10, "ok": 2}}}}
    sc._jsave(sc.FALLBACK_USAGE_FILE, u)
    sc._fallback_once("first provider first")
    expect(asked == ["openai/gpt-oss-120b"], f"T11 the first provider answers first, whatever the overflow's score: {asked}")
    script["qwen/qwen3.8-27b"] = [R(429, "Rate limit reached (TPM): try again in 20s", headers={"retry-after": "20"})]
    script["openai/gpt-oss-120b"] = [R(429, "Rate limit reached (TPM): try again in 20s", headers={"retry-after": "20"})]
    asked.clear()
    out = sc._fallback_once("overflow")
    expect(out == "from nvidia/big:free" and sorted(asked[:2]) == ["openai/gpt-oss-120b", "qwen/qwen3.8-27b"]
           and asked[2:] == ["nvidia/big:free"],
           f"T11 with the first provider cooling, the overflow answers in the same call: {asked}")
    reset()
    script["qwen/qwen3.8-27b"] = [R(429, "try again in 20s", headers={"retry-after": "20"})]
    script["openai/gpt-oss-120b"] = [R(429, "try again in 20s", headers={"retry-after": "20"})]
    script["nvidia/big:free"] = [R(429, '{"error":{"message":"Rate limit exceeded: free-models-per-day. Add 10 credits"}}')]
    script["google/small:free"] = [R(200, "{}", {"choices": [{"message": {"content": None, "reasoning": "..."}}]})]
    try:
        sc._fallback_once("all busy")
        r = "answered"
    except Exception as e:
        r = e
    d = sc._fallback_today()[1]
    expect(d["members"][O1]["used_up"] and d["members"][O2]["last_error"] == "empty reply" and isinstance(r, Exception),
           f"T12 OpenRouter's 'free-models-per-day' 429 is a daily limit; an empty reply is a failure: {r}")
    reset()
    d = sc._fallback_today()
    for mid in (O1, O2):
        sc._member_day(d[1], mid)["calls"] = 23
    for mid in (Q, G):
        sc._member_day(d[1], mid).update(cool_until=time.time() + 30)
    sc._jsave(sc.FALLBACK_USAGE_FILE, d[0])
    order = [m["id"] for m in sc._pool_order(sc.fallback_pool(), d[0], d[1])]
    expect(O1 not in order and O2 not in order, f"T13 our own cap for the overflow (45 a day) holds: {order}")
    reset()
    sel = sc.fallback_selftest()
    expect([x["member"] for x in sel.get("pool", [])] == [Q, G, O1, O2] and all(x["ok"] for x in sel["pool"])
           and "sk-or-v1" not in json.dumps(sel), f"T14 the Run-workflow test tries every member: {[(x['member'], x['ok']) for x in sel.get('pool', [])]}")
    for k in ("SWINGS_FALLBACK2_BASE_URL", "SWINGS_FALLBACK2_API_KEY", "SWINGS_FALLBACK2_MODEL"):
        os.environ.pop(k, None)
finally:
    sc.requests.post = real_post
    sc._jsave(sc.FALLBACK_USAGE_FILE, {})
    for k in ("SWINGS_FALLBACK_BASE_URL", "SWINGS_FALLBACK_API_KEY", "SWINGS_FALLBACK_MODEL"):
        os.environ.pop(k, None)

expect({"fallback_pool", "_fallback_once", "fallback_ready", "pool_status"} <= sc.HEAL_PROTECTED, "T9 protected from self-fixes")
print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
