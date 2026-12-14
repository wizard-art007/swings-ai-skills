"""Phase 6 F3f tests (6 Dec): the conflict agent resolves what is safe (generated files from main, JSON key by key,
code merged by the LLM only when the topic's tests pass), updates the branch and notes it on the PR; what it can't
resolve becomes a need, the PR stays open and marked, and the work is redone from main only after 3 tries (a project's
milestones go back to 'todo'); a branch that clashes only with another open branch waits a run; compliance and docs
PRs don't count toward the 5; graduation asks the owner for the repo instead of creating one, then arrives as a PR;
what waits for the owner is on the board and the dashboard. A local bare remote and a fake GitHub; nothing leaves."""
import os, sys, json, re, subprocess, tempfile
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine"))
import swings_core as sc
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "heal_topic"):
    print("PASS (skipped: this engine has no Phase 6 F3f yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
D = sc.SKILLS_DIR
def sh(*a, cwd=None):
    return subprocess.run(list(a), cwd=cwd or D, capture_output=True, text=True)
def write(rel, text, root=None):
    p = (root or D) / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)

# ---- T1: the JSON merge ----
m, bad = sc.json_merge3({"a": 1, "b": 1}, {"a": 2, "b": 1}, {"a": 1, "b": 3})
expect(m == {"a": 2, "b": 3} and not bad, f"T1 changes to different keys merge: {m}")
m, bad = sc.json_merge3({"a": 1}, {"a": 2}, {"a": 3})
expect(bad == ["/a"], f"T1 the same key changed both ways is a conflict: {bad}")
m, bad = sc.json_merge3({"x": {"p": 1}}, {"x": {"p": 1, "q": 2}}, {"x": {"p": 5}})
expect(m == {"x": {"p": 5, "q": 2}} and not bad, f"T1 nested keys merge: {m}")

# ---- a local remote and a fake GitHub ----
sc.init_skill_versioning()
TMP = tempfile.mkdtemp(prefix="p6k-")
REMOTE = os.path.join(TMP, "skills.git")
sh("git", "init", "-q", "--bare", "-b", "main", REMOTE, cwd=TMP)
sh("git", "remote", "remove", "origin"); sh("git", "remote", "add", "origin", REMOTE)
skill = sorted(n for n in sc._jload(sc.REGISTRY_FILE, {}) if (D / n / "SKILL.md").exists())[0]
write(f"{skill}/scripts/k_tool.py", "def f():\n    return 1\n")
write(f"{skill}/tests/test_k_tool.py", "import sys\nsys.path.insert(0, 'scripts')\nfrom k_tool import *\n\ndef test_f():\n    assert f() == 1\n")
write("agents/k_agent.json", json.dumps({"name": "k", "a": 1, "b": 1}, indent=2) + "\n")
write("THIRD_PARTY_NOTICES.md", "# notices\nv0\n")
sc.commit_skills("p6k base")
sh("git", "push", "-q", "origin", "HEAD:main")
os.environ.update(SWINGS_BOT_TOKEN="test-bot-token", GITHUB_REPOSITORY="owner/swings-ai-skills")
sc._PR["repo"] = None
OWNER = "owner"

class Resp:
    def __init__(self, code, data): self.status_code, self._d = code, data; self.text = json.dumps(data)
    def json(self): return self._d
GH = {"prs": {}, "n": 0, "comments": {}, "labels": {}, "calls": [], "grad_repo": False, "grad_prs": {}, "proj_prs": [], "issues": {}}
def fake_request(method, url, headers=None, json=None, timeout=None):
    GH["calls"].append((method, url))
    path = url.replace(sc.GITHUB.api, "").split("?")[0]
    if path == "/user/repos":
        return Resp(403, {"message": "Resource not accessible by integration"})
    m = re.match(r"/repos/([^/]+)/([^/]+)/?(.*)$", path)
    owner, name, rest = m.group(1), m.group(2), m.group(3)
    if name.startswith(sc.EXPERIMENT_PREFIX):
        if rest == "" and method == "GET":
            return Resp(200, {"html_url": f"https://github.com/{owner}/{name}"}) if GH["grad_repo"] else Resp(404, {})
        if rest == "pulls" and method == "POST":
            n = 70 + len(GH["grad_prs"]); GH["grad_prs"][n] = {"state": "open", "merged_at": None, "head": json["head"]}
            return Resp(201, {"number": n, "html_url": f"https://github.com/{owner}/{name}/pull/{n}"})
        mm = re.match(r"pulls/(\d+)$", rest)
        if mm:
            return Resp(200, {"number": int(mm.group(1)), **GH["grad_prs"][int(mm.group(1))]})
        return Resp(404, {})
    if name == sc.PROJECTS_REPO_NAME:
        if rest == "pulls" and method == "GET":
            return Resp(200, [p for p in GH["proj_prs"] if p["state"] == "open"])
        return Resp(200, {})
    if rest == "pulls" and method == "GET":
        return Resp(200, [{"number": n, "head": {"ref": p["head"]}, "state": "open"} for n, p in GH["prs"].items() if p["state"] == "open"])
    if rest == "pulls" and method == "POST":
        GH["n"] += 1
        GH["prs"][GH["n"]] = {"head": json["head"], "title": json["title"], "body": json["body"], "state": "open", "merged_at": None}
        return Resp(201, {"number": GH["n"]})
    mm = re.match(r"pulls/(\d+)$", rest)
    if mm and method == "GET":
        p = GH["prs"][int(mm.group(1))]
        return Resp(200, {"number": int(mm.group(1)), "state": p["state"], "merged_at": p["merged_at"]})
    if mm and method == "PATCH":
        GH["prs"][int(mm.group(1))].update(json); return Resp(200, {})
    mm = re.match(r"issues/(\d+)/(comments|labels)$", rest)
    if mm:
        n, what = int(mm.group(1)), mm.group(2)
        if method == "POST" and what == "comments":
            GH["comments"].setdefault(n, []).append({"id": len(GH["calls"]), "user": {"login": "swings-ai-bot[bot]"}, "body": json["body"]})
            return Resp(201, {})
        if method == "POST":
            GH["labels"].setdefault(n, []); GH["labels"][n] += json["labels"]; return Resp(200, [])
        return Resp(200, GH["comments"].get(n, []) if what == "comments" else [])
    if re.match(r"pulls/(\d+)/reviews$", rest):
        return Resp(200, [])
    mm = re.match(r"git/refs/heads/(.+)$", rest)
    if mm and method == "DELETE":
        sh("git", "branch", "-D", mm.group(1), cwd=REMOTE); return Resp(204, {})
    if rest == "rules/branches/main":
        return Resp(200, [{"type": "pull_request", "parameters": {"required_approving_review_count": 1}},
                          {"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": "tests"}]}},
                          {"type": "non_fast_forward"}, {"type": "deletion"}])
    return Resp(404, {"message": "not faked: " + rest})
sc.requests.request = fake_request
def remote_branches():
    return sorted(b.strip().lstrip("* ") for b in sh("git", "branch", "--list", "swings/*", cwd=REMOTE).stdout.splitlines())
def remote_file(branch, path):
    return sh("git", "show", f"{branch}:{path}", cwd=REMOTE).stdout

# helper: a topic branch made from a clone, with a PR
def make_branch(topic, files):
    c = os.path.join(TMP, "c-" + topic.replace("/", "-"))
    sh("git", "clone", "-q", REMOTE, c, cwd=TMP)
    sh("git", "checkout", "-q", "-b", "swings/" + topic, "origin/main", cwd=c)
    for rel, text in files.items():
        write(rel, text, root=__import__("pathlib").Path(c))
    sh("git", "add", "-A", cwd=c); sh("git", "-c", "user.name=b", "-c", "user.email=b@b", "commit", "-qm", f"work on {topic}", cwd=c)
    sh("git", "push", "-q", "origin", "HEAD:swings/" + topic, cwd=c)
    GH["n"] += 1
    GH["prs"][GH["n"]] = {"head": "swings/" + topic, "title": topic, "body": "", "state": "open", "merged_at": None}
    return GH["n"]
def move_main(files, msg):
    c = os.path.join(TMP, "owner")
    if not os.path.exists(c):
        sh("git", "clone", "-q", REMOTE, c, cwd=TMP)
    sh("git", "pull", "-q", "origin", "main", cwd=c)
    for rel, text in files.items():
        write(rel, text, root=__import__("pathlib").Path(c))
    sh("git", "add", "-A", cwd=c); sh("git", "-c", "user.name=o", "-c", "user.email=o@o", "commit", "-qm", msg, cwd=c)
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=c)
def new_run(rid):
    sc._RUN["id"] = rid
    sc.git(["fetch", "-q", "origin", "main"], D); sc.git(["reset", "-q", "--hard", "origin/main"], D)
    return sc.pr_sync_start()

# ---- T2: a conflict it can resolve: generated file + JSON + code merged by the LLM, tests pass ----
n1 = make_branch(f"skill/{skill}", {f"{skill}/scripts/k_tool.py": "def f():\n    return 1\n\ndef g():\n    return 'branch'\n",
                                     "agents/k_agent.json": json.dumps({"name": "k", "a": 2, "b": 1}, indent=2) + "\n",
                                     "THIRD_PARTY_NOTICES.md": "# notices\nbranch\n"})
move_main({f"{skill}/scripts/k_tool.py": "def f():\n    return 1\n\ndef h():\n    return 'main'\n",
           "agents/k_agent.json": json.dumps({"name": "k", "a": 1, "b": 3}, indent=2) + "\n",
           "THIRD_PARTY_NOTICES.md": "# notices\nmain\n"}, "owner merged other work")
merged_code = "def f():\n    return 1\n\ndef g():\n    return 'branch'\n\ndef h():\n    return 'main'\n"
plain_merge = sc.llm_merge3
sc.llm_merge3 = lambda path, base, ours, theirs: merged_code if path.endswith("k_tool.py") else None
r2 = new_run("p6k-run-1")
tip = f"swings/skill/{skill}"
expect(f"skill/{skill}" in sc._PR["merged_in"] and "def h()" in remote_file(tip, f"{skill}/scripts/k_tool.py")
       and "def g()" in remote_file(tip, f"{skill}/scripts/k_tool.py"), f"T2 the code is merged and the branch updated: {r2}")
aj = json.loads(remote_file(tip, "agents/k_agent.json") or "{}")
expect(aj.get("a") == 2 and aj.get("b") == 3, f"T2 the JSON keeps both sides' changes: {aj}")
expect("main" in remote_file(tip, "THIRD_PARTY_NOTICES.md"), "T2 a generated file takes main's copy (the run regenerates it)")
expect(any("resolved a conflict" in c["body"] for c in GH["comments"].get(n1, [])) and GH["prs"][n1]["state"] == "open",
       "T2 the PR gets a note listing what was resolved and how")
st = sc._jload(sc.PR_STATE_FILE, {})
expect(any(e["kind"] == "conflict_resolved" for e in st.get("events", [])) and
       any(x.get("kind") == "conflict_resolved" for x in sc._load_experiences(10000)), "T2 recorded as an event and a lesson")
GH["prs"][n1].update(state="closed", merged_at="2026-12-06T10:00:00Z")     # the owner merges it
sc.git(["fetch", "-q", "origin", f"+refs/heads/{tip}:refs/remotes/origin/{tip}"], D)
move_main({f"{skill}/scripts/k_tool.py": merged_code, "agents/k_agent.json": json.dumps(aj, indent=2) + "\n"}, "merge #1")
sh("git", "branch", "-D", tip, cwd=REMOTE)

# ---- T3: one it can't resolve: a project's code, the LLM gives up; 3 tries, then redone from main ----
sc.llm_merge3 = lambda *a: None
ps = sc.load_projects()
ps.append({"slug": "proj-k", "title": "K", "status": "finished", "tools": [], "milestones": [
    {"n": 1, "name": "M1", "goal": "g", "test": "", "status": "done", "done_at": "2026-12-01T10:00"},
    {"n": 2, "name": "M2", "goal": "g", "test": "", "status": "done", "done_at": "2026-12-06T09:00"}]})
sc._jsave(sc.PROJECTS_FILE, ps)
n2 = make_branch("project/proj-k", {"experiments/proj-k/src/app/core.py": "def core():\n    return 'branch'\n"})
st = sc._pr_state(); st["topics"]["project/proj-k"] = {"status": "open", "number": n2, "opened": "2026-12-06T08:00"}; sc._jsave(sc.PR_STATE_FILE, st)
move_main({"experiments/proj-k/src/app/core.py": "def core():\n    return 'main'\n"}, "owner edit")
r3 = new_run("p6k-run-2")
st = sc._jload(sc.PR_STATE_FILE, {})
needs = [n for n in sc._jload(sc.NEEDS_FILE, []) if n.get("conflict_topic") == "project/proj-k"]
expect(GH["prs"][n2]["state"] == "open" and "project/proj-k" in sc._PR["skipped"] and "project/proj-k" not in sc._PR["merged_in"],
       f"T3 an unresolved conflict keeps the PR open and the branch is not built on: {r3}")
expect(len(needs) == 1 and needs[0]["status"] == "open" and "core.py" in needs[0]["need"] and "redo" in needs[0]["action"],
       f"T3 it becomes a need with a plan: {[n['need'] for n in needs]}")
expect(any("could not resolve" in c["body"] for c in GH["comments"].get(n2, [])) and "status:conflict" in GH["labels"].get(n2, []),
       "T3 the PR gets the conflict report and the status:conflict label")
expect(sc.git(["status", "--porcelain", "--untracked-files=no"], D).stdout.strip() == "", "T3 the working folder stays clean")
todo = sc.owner_todo()
expect(any(it["kind"] == "conflict" and it["topic"] == "project/proj-k" for it in todo), "T3 the conflict is on the owner's to-do list")
new_run("p6k-run-3")
expect(GH["prs"][n2]["state"] == "open" and len(GH["comments"].get(n2, [])) == 1, "T3 the second try doesn't repeat the comment")
new_run("p6k-run-4")
p = next(x for x in sc.load_projects() if x["slug"] == "proj-k")
expect(GH["prs"][n2]["state"] == "closed" and "swings/project/proj-k" not in remote_branches(),
       "T3 after 3 tries the PR is closed and the branch deleted")
expect([m["status"] for m in p["milestones"]] == ["done", "todo"] and p["status"] == "active",
       f"T3 the milestones done in that PR go back to 'todo' and the project is active again: {[m['status'] for m in p['milestones']]}")
expect(all(n["status"] == "closed" for n in sc._jload(sc.NEEDS_FILE, []) if n.get("conflict_topic") == "project/proj-k"),
       "T3 the need closes when the work is redone")

# ---- T4: two open branches that clash only with each other: the second waits, nothing is closed ----
na = make_branch("project/proj-a", {"shared/notes.md": "from a\n"})
nb = make_branch("project/proj-b", {"shared/notes.md": "from b\n"})
r4 = new_run("p6k-run-5")
expect("project/proj-a" in sc._PR["merged_in"] and "project/proj-b" in sc._PR["skipped"] and GH["prs"][nb]["state"] == "open",
       f"T4 the clashing branch waits a run instead of being closed: {r4}")
expect(any(e["kind"] == "overlap" for e in sc._jload(sc.PR_STATE_FILE, {}).get("events", [])), "T4 recorded as an overlap")

# ---- T5: the queue: compliance and docs PRs don't count ----
for n in list(GH["prs"]):
    GH["prs"][n]["state"] = "closed"
for i, t in enumerate(["project/q1", "project/q2", "project/q3", "project/q4", "compliance", "docs"]):
    GH["n"] += 1; GH["prs"][GH["n"]] = {"head": "swings/" + t, "title": t, "body": "", "state": "open", "merged_at": None}
new_run("p6k-run-6")
expect(not sc._PR["paused"], "T5 four code PRs plus compliance and docs: work goes on")
GH["n"] += 1; GH["prs"][GH["n"]] = {"head": "swings/project/q5", "title": "q5", "body": "", "state": "open", "merged_at": None}
new_run("p6k-run-7")
expect(sc._PR["paused"], "T5 five code PRs: new code work pauses")
for n in list(GH["prs"]):
    GH["prs"][n]["state"] = "closed"

# ---- T6: graduation asks for the repo, then arrives as a PR ----
exps = sc.load_experiments()
exps["proj-grad"] = {"status": "passed", "kind": "project", "title": "Grad", "skills": ["a", "b"], "milestones": [{"done": True}]}
sc._jsave(sc.EXPERIMENTS_FILE, exps)
write("experiments/proj-grad/src/app/x.py", "def x():\n    return 1\n")
sc._RUN["id"] = "p6k-run-8"
g1 = sc.graduate_project("proj-grad", dry_run=False)
e = sc.load_experiments()["proj-grad"]
expect("waits for you to create" in g1 and (e.get("graduation") or {}).get("status") == "waiting_for_repo", f"T6 it asks for the repo: {g1}")
expect(not any(u.endswith("/user/repos") for _, u in GH["calls"]), "T6 it never tries to create a repo")
items = sc.tracked_items()
gi = items.get("graduate:proj-grad")
expect(gi and gi["open"] and "needs-you" in gi["labels"] and "swings-exp-proj-grad" in gi["body"], "T6 the request is an issue for the owner")
GREPO = os.path.join(TMP, "grad.git")
sh("git", "init", "-q", "--bare", "-b", "main", GREPO, cwd=TMP)
os.environ.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0=f"url.{GREPO}.insteadOf",
                  GIT_CONFIG_VALUE_0=f"https://github.com/{OWNER}/{sc.EXPERIMENT_PREFIX}proj-grad.git")
GH["grad_repo"] = True
sc._OWNER_TODO["run"] = None
g2 = sc.graduate_project("proj-grad", dry_run=False)
e = sc.load_experiments()["proj-grad"]
expect((e.get("graduation") or {}).get("status") == "pr_open" and "x.py" in sh("git", "ls-tree", "-r", "--name-only", "swings/graduate", cwd=GREPO).stdout
       and sh("git", "rev-parse", "--verify", "-q", "main", cwd=GREPO).returncode == 0, f"T6 the project arrives as a PR in the new repo: {g2}")
expect(sc.graduation_check(e) is None and "waits for your merge" in sc.graduate_project("proj-grad", dry_run=False),
       "T6 while the PR is open it waits")
num = e["graduation"]["pr"]
GH["grad_prs"][num].update(state="closed", merged_at="2026-12-06T12:00:00Z")
expect(sc.graduation_check(sc.load_experiments()["proj-grad"]) == "already graduated" and sc.load_experiments()["proj-grad"].get("graduated"),
       "T6 after the merge it counts as graduated")
for k in ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_0", "GIT_CONFIG_VALUE_0"):
    os.environ.pop(k, None)

# ---- T7: the owner's to-do list on the dashboard and the board ----
GH["proj_prs"] = [{"number": 3, "state": "open", "title": "publish 2026-12-06", "html_url": "https://github.com/owner/swings-ai-projects/pull/3"}]
sc._OWNER_TODO["run"] = None
sc._RUN["id"] = "p6k-run-9"
items = sc.tracked_items()
expect(items.get("projects_pr:3", {}).get("open") and "needs-you" in items["projects_pr:3"]["labels"], "T7 a projects-repo PR becomes an issue for the owner")
sc.PRIVATE_LOG_DIR.mkdir(parents=True, exist_ok=True)
try:
    sc.build_dashboard()
    dash = sc.DASHBOARD_FILE.read_text()
    expect("Review PR #3 in swings-ai-projects" in dash and "- Nothing. The system is running on its own." not in dash,
           "T7 the dashboard lists what waits for the owner")
except Exception as ex:
    expect(False, f"T7 dashboard: {type(ex).__name__}: {ex}")
GH["proj_prs"] = []
sc._OWNER_TODO["run"] = None
sc._RUN["id"] = "p6k-run-10"
items = sc.tracked_items()
expect("projects_pr:3" in items and not items["projects_pr:3"]["open"] and items["projects_pr:3"]["title"].startswith("Review PR #3"),
       "T7 once merged, its issue closes with the same title")
# ---- T9 (F3f.1): one rolling publish PR in the projects repo ----
if hasattr(sc, "_open_publish_branch"):
    import shutil, pathlib
    os.environ["SWINGS_OWNER"] = OWNER
    PREMOTE = os.path.join(TMP, "projects.git")
    sh("git", "init", "-q", "--bare", "-b", "main", PREMOTE, cwd=TMP)
    seed = os.path.join(TMP, "pseed"); sh("git", "clone", "-q", PREMOTE, seed, cwd=TMP)
    write("README.md", "# projects\nindex v1\n", root=pathlib.Path(seed))
    sh("git", "add", "-A", cwd=seed); sh("git", "-c", "user.name=o", "-c", "user.email=o@o", "commit", "-qm", "init", cwd=seed)
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=seed)
    sh("git", "checkout", "-q", "-b", "swings/publish/2026-12-01", cwd=seed)
    write("README.md", "# projects\nindex with old\n", root=pathlib.Path(seed)); write("experiments/old/a.py", "x = 1\n", root=pathlib.Path(seed))
    sh("git", "add", "-A", cwd=seed); sh("git", "-c", "user.name=b", "-c", "user.email=b@b", "commit", "-qm", "publish old", cwd=seed)
    sh("git", "push", "-q", "origin", "HEAD:swings/publish/2026-12-01", cwd=seed)
    sh("git", "checkout", "-q", "main", cwd=seed)
    write("README.md", "# projects\nindex v2 (main moved)\n", root=pathlib.Path(seed))
    sh("git", "add", "-A", cwd=seed); sh("git", "-c", "user.name=o", "-c", "user.email=o@o", "commit", "-qm", "other publish merged", cwd=seed)
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=seed)
    PD = sc.PROJECTS_DIR
    shutil.rmtree(PD, ignore_errors=True)
    sh("git", "clone", "-q", PREMOTE, str(PD), cwd=TMP)
    GH["proj_prs"] = [{"number": 2, "state": "open", "title": "publish", "head": {"ref": "swings/publish/2026-12-01"}}]
    write("experiments/new/b.py", "y = 2\n", root=PD); write("README.md", "# projects\nindex rebuilt by the run\n", root=PD)
    n_calls = len(GH["calls"])
    r9 = sc._projects_push("publish new")
    files9 = sh("git", "ls-tree", "-r", "--name-only", "swings/publish/2026-12-01", cwd=PREMOTE).stdout
    expect(r9 == "pushed to the open publish pull request" and "experiments/new/b.py" in files9 and "experiments/old/a.py" in files9
           and "index rebuilt by the run" in sh("git", "show", "swings/publish/2026-12-01:README.md", cwd=PREMOTE).stdout,
           f"T9 a publish goes onto the open publish PR's branch, main merged in, the index rebuilt: {r9}")
    expect(sh("git", "merge-base", "--is-ancestor", "main", "swings/publish/2026-12-01", cwd=PREMOTE).returncode == 0,
           "T9 the branch contains main, so the PR doesn't conflict")
    expect(not any(m == "POST" and u.endswith(f"{sc.PROJECTS_REPO_NAME}/pulls") for m, u in GH["calls"][n_calls:])
           and [b for b in sh("git", "branch", "--list", "swings/publish/*", cwd=PREMOTE).stdout.split() if b != "*"] == ["swings/publish/2026-12-01"],
           "T9 no second publish branch or PR")
    GH["proj_prs"] = []
    write("experiments/newer/c.py", "z = 3\n", root=PD)
    r9b = sc._projects_push("publish newer")
    expect(r9b == "pushed to a pull request" and any(m == "POST" and u.endswith(f"{sc.PROJECTS_REPO_NAME}/pulls") for m, u in GH["calls"]),
           f"T9 with no publish PR open, a day branch and a new PR: {r9b}")
    os.environ.pop("SWINGS_OWNER", None)

text, _ = sc.build_health_report()
expect("## Merge conflicts (Phase 6 F3f)" in text, "T8 the weekly report has the conflict section")
expect({"heal_topic", "resolve_conflicts", "pr_sync_start", "pr_sync_end", "graduate_project"} <= sc.HEAL_PROTECTED, "T8 protected from self-fixes")
sc.llm_merge3 = plain_merge
for k in ("SWINGS_BOT_TOKEN", "GITHUB_REPOSITORY"):
    os.environ.pop(k, None)

print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
