"""Phase 6 F4 tests (6 Dec): sandboxed code's requests go through the engine's logging proxy; the proxy refuses local
and private addresses and other ports, keeps the per-host rate and the run and day budgets (refusing, never failing),
and logs each request; the sandbox gets an allow-listed environment with no secret; the probe finds secrets and
readable private files; without the firewall the network stays closed; the self-checks name the new rules. Only local
test servers are used; nothing leaves the machine."""
import os, sys, json, re, tempfile, threading, socket, http.server, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine"))
import swings_core as sc
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "start_proxy"):
    print("PASS (skipped: this engine has no Phase 6 F4 yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
sc._RUN["id"] = "p6d-run"

# a local web server (the only 'internet' these tests use)
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"hello from the test server " * 40
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a):
        pass
web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=web.serve_forever, daemon=True).start()
WPORT = web.server_address[1]

port = sc.start_proxy()
for k in ("NO_PROXY", "no_proxy"):                # urllib would skip the proxy for 127.0.0.1 otherwise
    os.environ[k] = ""
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": f"http://127.0.0.1:{port}", "https": f"http://127.0.0.1:{port}"}))
def get(url):
    try:
        r = opener.open(url, timeout=10); return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return type(e).__name__, b""
def reset(**kw):
    sc._NET.update({"log": [], "requests": 0, "bytes": 0, "refused": {}, "per_host": {}, "warned": set(), "day_used": 0, **kw})

# ---- refusals with the real address rules ----
reset()
code, body = get(f"http://127.0.0.1:{WPORT}/x")
expect(code == 403 and b"port" in body, f"T1 other ports than 80 and 443 are refused: {code} {body[:60]}")
sc.NET_ALLOWED_PORTS.add(WPORT)
code, body = get(f"http://127.0.0.1:{WPORT}/x")
expect(code == 403 and b"private" in body, f"T1 local and private addresses are refused: {code} {body[:70]}")
for ip in ("169.254.169.254", "10.0.0.5", "192.168.1.1", "172.20.0.1", "0.0.0.0", "::1"):
    expect(sc._addr_blocked(ip), f"T1 {ip} counts as local or private")
expect(not sc._addr_blocked("140.82.112.3"), "T1 a public address is allowed")
expect(sc._NET["log"] and sc._NET["log"][-1]["status"] == "refused", "T1 refusals are logged too")

# ---- a real request through the proxy (the test lets 127.0.0.1 through for its own server) ----
blocked = sc._addr_blocked
sc._addr_blocked = lambda ip: False if ip == "127.0.0.1" else blocked(ip)
reset()
code, body = get(f"http://127.0.0.1:{WPORT}/page")
for _ in range(50):                               # the proxy logs a request when its connection closes
    if sc._NET["log"]:
        break
    sc.time.sleep(0.1)
e = sc._NET["log"][-1] if sc._NET["log"] else {}
expect(code == 200 and body.startswith(b"hello"), f"T2 a request goes through the proxy: {code}")
expect(e.get("host") == "127.0.0.1" and e.get("method") == "GET" and str(e.get("status")) == "200" and e.get("bytes", 0) > 1000,
       f"T2 it is logged with host, method, status and bytes: {e}")
# a CONNECT tunnel (what HTTPS uses): only host and bytes are seen
s = socket.create_connection(("127.0.0.1", port), timeout=10)
s.sendall(f"CONNECT 127.0.0.1:{WPORT} HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n".encode())
first = s.recv(200)
s.sendall(b"GET /t HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
got = b""
while True:
    d = s.recv(65536)
    if not d:
        break
    got += d
s.close()
sc.time.sleep(0.3)
t = sc._NET["log"][-1]
expect(first.startswith(b"HTTP/1.1 200") and b"hello" in got and t["method"] == "CONNECT" and t["status"] == "tunnel"
       and t["bytes"] > 1000, f"T2 an HTTPS-style tunnel is logged by host and bytes only: {t}")

# ---- budgets: never fail the run, refuse and warn once ----
reset()
ORIG_RATE = sc.NET_HOST_PER_MIN
sc.NET_HOST_PER_MIN = 3
codes = [get(f"http://127.0.0.1:{WPORT}/r{i}")[0] for i in range(5)]
expect(codes[:3] == [200, 200, 200] and codes[3:] == [403, 403], f"T3 the per-host rate stops a loop: {codes}")
sc.NET_HOST_PER_MIN = ORIG_RATE
reset()
sc.NET_RUN_REQUESTS, keep = 2, sc.NET_RUN_REQUESTS
codes = [get(f"http://127.0.0.1:{WPORT}/b{i}")[0] for i in range(3)]
sc.NET_RUN_REQUESTS = keep
expect(codes == [200, 200, 403] and any("budget" in k for k in sc._NET["refused"]), f"T3 the run budget refuses, never fails: {codes}")
reset(day_used=sc.NET_DAY_REQUESTS)
expect(get(f"http://127.0.0.1:{WPORT}/d")[0] == 403, "T3 the day budget carries over from earlier runs")
reset()
sc.NET_HOST_PER_MIN = 1
for i in range(4):
    get(f"http://127.0.0.1:{WPORT}/w{i}")
sc.NET_HOST_PER_MIN = ORIG_RATE
warns = [l for l in open(sc._RUN["file"]).read().splitlines() if "proxy refused" in l] if sc._RUN.get("file") else []
expect(sc._NET["refused"] and len([w for w in warns if "rate" in w]) <= 1, f"T3 one warning per host and reason: {len(warns)}")
sc._addr_blocked = blocked

# ---- the sandbox environment ----
os.environ.update(SWINGS_BOT_TOKEN="ghs_" + "a" * 36, GEMINI_API_KEY="AIza" + "b" * 35, MY_SECRET="c" * 20)
sc._NET.update(open=True, port=port)
env = sc._safe_env("/tmp/x")
expect(not any(any(h in k.upper() for h in sc.SECRET_HINTS) for k in env) and "ghs_" not in json.dumps(env),
       f"T4 the sandbox environment is an allow-list with no secret: {sorted(env)}")
expect(env.get("HTTPS_PROXY") == f"http://127.0.0.1:{port}" and env.get("SWINGS_NETWORK") == "proxy" and env["HOME"] == "/tmp/x",
       "T4 with the network open, the proxy address is set")
sc._NET["open"] = False
expect(sc._safe_env("/tmp/x").get("SWINGS_NETWORK") == "off" and "HTTPS_PROXY" not in sc._safe_env("/tmp/x"),
       "T4 with it closed, no proxy and SWINGS_NETWORK=off")
expect(sc._redact("token ghs_" + "z" * 36 + " and gsk_" + "y" * 30) .count("[REDACTED]") == 2, "T4 App and Groq tokens are redacted now")

# ---- the probe ----
sc.PRIVATE_LOG_DIR.mkdir(exist_ok=True)
(sc.PRIVATE_LOG_DIR / "secret.txt").write_text("private")
sc._NET.update(open=False, port=port)
ok, findings = sc.sandbox_probe()
nobody = "nobody" in sc._PLAIN_SANDBOX[2]
expect(not any("secret" in f for f in findings), f"T5 the probe finds no secret in the sandbox environment: {findings}")
if nobody:
    expect(not any("readable" in f for f in findings), f"T5 as 'nobody' the private folders can't be read: {findings}")
else:
    expect(any("readable" in f for f in findings) and not ok,
           f"T5 where the sandbox is the same user, the probe reports the private folders as readable: {findings}")
big = {f"P6D_BIG_{i}": "x" * 80 for i in range(150)}      # GitHub's runner has a long environment (13 Dec)
os.environ.update(big)
okb, fb = sc.sandbox_probe()
for k in big:
    os.environ.pop(k, None)
expect(not any("did not report" in f for f in fb), f"T5 a long environment still gives a whole probe report: {fb}")
plain_env = sc._safe_env
sc._safe_env = lambda home: {**plain_env(home), "LEAKED_TOKEN": "ghs_" + "q" * 36}
ok2, f2 = sc.sandbox_probe()
pdir = sc.Path(tempfile.mkdtemp(prefix="p6d-leak-"))
_, seen = sc._plain_run_sandboxed(pdir, [sys.executable, "-c", "import os; print('LEAK', 'LEAKED_TOKEN' in os.environ)"], timeout=60)
sc._safe_env = plain_env
if "LEAK True" in seen:
    expect(not ok2 and any("secret" in f for f in f2), f"T5 a secret slipped into the sandbox fails the probe: {f2}")
else:   # e.g. GitHub's runner: sudo drops the variable before the sandbox starts, so there is nothing to find
    expect(ok2 or not any("secret" in f for f in f2), f"T5 a secret the sandbox never receives is not reported ({seen.strip()[-40:]})")

# ---- opening the network: closed unless the firewall rule is in and the probe is clean ----
sc.stop_proxy()
mode = sc.open_network()
if not sc._NET["firewall"]:
    expect(not sc._NET["open"] and mode.startswith("closed") and sc.SANDBOX_MODE == sc._PLAIN_SANDBOX[2],
           f"T6 without the firewall rule the network stays closed: {mode}")
else:
    expect(sc._NET["open"] == bool(sc._NET["probe"]["ok"]), f"T6 the network opens only with a clean probe: {mode}")
sc._close_network("test done")                     # takes out any real firewall rule this test put in
plain_fw, plain_probe = sc.install_firewall, sc.sandbox_probe
plain_rm = sc.remove_firewall
sc.install_firewall = lambda p: True
sc.sandbox_probe = lambda: (False, ["a direct connection skipped the proxy"])
sc.remove_firewall = lambda p: None
mode2 = sc.open_network()
expect(not sc._NET["open"] and "probe failed" in mode2 and sc.SANDBOX_PREFIX == sc._PLAIN_SANDBOX[1],
       f"T6 a failed probe closes the network again for the run: {mode2}")
sc.install_firewall, sc.sandbox_probe = plain_fw, plain_probe

# ---- run end, self-checks, protection ----
sc._NET["firewall"] = False
sc._NET.update(mode="test", log=[{"ts": "t", "host": "example.org", "port": 443, "method": "CONNECT", "status": "tunnel", "bytes": 10}],
               requests=1, bytes=10, refused={"rate: x": 1})
last = sc.close_run_network()
st = sc._jload(sc.NET_STATE, {})
expect(st.get("day_requests", 0) >= 1 and "example.org" in last["new_hosts"] and (sc.PRIVATE_LOG_DIR / "network" / "p6d-run.jsonl").exists(),
       f"T7 run end writes the request log, the day's count and the new hosts: {last}")
real_private = sc._repo_private
sc._repo_private = lambda name: True        # Colab's test runs can find the owner's token; no live GitHub call here
try:
    names = [i["name"] for i in sc.check_invariants(repair=False)]
finally:
    sc._repo_private = real_private
expect("sandbox isolates the network" not in names and (sc.IN_COLAB or {"sandbox holds no secrets", "sandbox traffic goes through the proxy"} <= set(names)),
       f"T8 the self-checks are the new ones: {names[:3]}")
expect({"_safe_env", "sandbox_probe", "open_network", "_net_admit", "_addr_blocked"} <= sc.CORE_PROTECTED <= sc.HEAL_PROTECTED,
       "T8 the guard rails are protected from self-fixes")
text, _ = sc.build_health_report()
expect("## Network (Phase 6 F4)" in text, "T8 the weekly report has the network section")
sc.remove_firewall = plain_rm
for k in ("SWINGS_BOT_TOKEN", "GEMINI_API_KEY", "MY_SECRET"):
    os.environ.pop(k, None)
web.shutdown()

print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
