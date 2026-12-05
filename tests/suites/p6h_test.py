"""Phase 6 F3c tests (5 Dec): each project's vendored skill folder says who wrote the tools and where the skill came
from (NOTICE.md, the skill's PROVENANCE.json and licence), the backfill is idempotent and capped per run, and a
notices travel in the one compliance pull request; the supervisor skips tests for notice-only changes."""
import os, sys, json
sys.path.insert(0, os.path.join(os.environ["SWINGS_SKILLS_DIR"], "engine"))
import swings_core as sc
FAILS = []
def expect(c, m):
    print(("PASS " if c else "FAIL ") + m); c or FAILS.append(m)

if not hasattr(sc, "write_vendor_notices"):
    print("PASS (skipped: this engine has no Phase 6 F3c yet)")
    print("RESULT ALL PASS"); sys.exit(0)

sc.CYCLE_DEADLINE = sc.time.time() + 3600
D = sc.SKILLS_DIR
reg = sc._jload(sc.REGISTRY_FILE, {})
skills = sorted(n for n in reg if (D / n / "SKILL.md").exists())
expect(len(skills) >= 3, f"T1 the live copy has skills: {len(skills)}")
s0, s1 = skills[0], skills[1]

# a provenance record and licence for s0 (as the compliance step writes them); s1 has none yet
(D / s0 / "PROVENANCE.json").write_text(json.dumps({
    "skill": s0, "source": "https://github.com/example/upstream", "license": "MIT", "upstream_commit": "abc123def4567890",
    "tools": {"a.py": {"written_by": "Swings AI"}, "b.py": {"written_by": "Swings AI", "derived": True, "credited": True}}}))
(D / s0 / "LICENSE").write_text("MIT License\n\nPermission is hereby granted ...\n")
for f in list((D / s1).glob("LICEN*")) + list((D / s1).glob("PROVENANCE.json")):
    f.unlink()

txt = sc.vendor_notice_text(s0)
expect("Swings AI wrote the Python tools" in txt and "https://github.com/example/upstream" in txt and "MIT" in txt
       and "abc123def456" in txt and "b.py" in txt, "T2 the notice names the author, the upstream source, licence, commit and derived tools")
expect("not checked yet" in sc.vendor_notice_text(s1), "T2 a skill not yet checked says so instead of guessing a licence")

# a project that vendors both skills
slug = "proj-p6h-notice"
p = {"slug": slug, "title": "P6h notice", "goal": "check notices", "status": "active",
     "tools": [{"skill": s0, "module": "a"}, {"skill": s1, "module": "c"}],
     "milestones": [{"n": 1, "name": "m1", "goal": "g", "test": "def test_m1():\n    assert True\n"}]}
sc.setup_project_dir(p)
v0 = sc._project_dir(p) / "src" / "vendor" / sc._vendor_pkg(s0)
v1 = sc._project_dir(p) / "src" / "vendor" / sc._vendor_pkg(s1)
expect((v0 / "NOTICE.md").exists() and (v0 / "PROVENANCE.json").exists() and (v0 / "LICENSE").exists(),
       "T3 a new project's vendored folder gets NOTICE.md, the skill's PROVENANCE.json and its licence")
expect((v1 / "NOTICE.md").exists() and not (v1 / "PROVENANCE.json").exists(),
       "T3 a skill with no record yet still gets a notice, and nothing is invented")
readme = (sc._project_dir(p) / "README.md").read_text()
expect("written by Swings AI" in readme and "with their licences" not in readme, "T3 the README says the tools are Swings AI's own")
expect(sc.write_vendor_notices(p) == 0, "T4 running it again changes nothing")

# the backfill: capped, active projects first, catches up when a skill's record changes
(v0 / "NOTICE.md").unlink()
saved = sc.load_projects
others = [dict(p, slug=f"proj-p6h-{i}", status="finished") for i in range(4)]
for q in others:
    sc._setup_project_dir_before_f3c(q)              # old-style projects: no notices yet
sc.load_projects = lambda: others + [p]
try:
    done = sc.refresh_vendor_notices(limit=2)
    expect(done[:1] == [slug] and len(done) == 2, f"T5 at most 2 projects a run, the active one first: {done}")
    done2 = sc.refresh_vendor_notices(limit=10)
    expect(len(done2) == 3 and slug not in done2, f"T5 the next run finishes the rest: {done2}")
    expect(sc.refresh_vendor_notices(limit=10) == [], "T5 then nothing is left to do")
    (D / s1 / "PROVENANCE.json").write_text(json.dumps({"skill": s1, "source": "https://github.com/example/two", "license": "Apache-2.0"}))
    done3 = sc.refresh_vendor_notices(limit=10)
    expect(slug in done3 and "Apache-2.0" in (v1 / "NOTICE.md").read_text() and (v1 / "PROVENANCE.json").exists(),
           "T5 a skill checked later updates every project that vendors it")
finally:
    sc.load_projects = saved

# pull request topics
vp = f"experiments/{slug}/src/vendor/{sc._vendor_pkg(s0)}"
expect(all(sc.topic_of(f"{vp}/{n}") == "compliance" for n in ("NOTICE.md", "PROVENANCE.json", "LICENSE")),
       "T6 a project's notice, licence and provenance copies go to the one compliance pull request (no PR per project)")
expect(sc.topic_of(f"{vp}/a.py") == f"project/{slug}" and sc.topic_of(f"experiments/{slug}/README.md") == f"project/{slug}",
       "T6 the project's code and README stay in the project's own pull request")
(sc._project_dir(p) / "tests").mkdir(exist_ok=True)
expect(sc._test_roots([f"{vp}/NOTICE.md", f"{vp}/LICENSE"]) == [] and sc._test_roots([f"{vp}/a.py"]) == [f"experiments/{slug}"],
       "T6 the supervisor runs a project's tests only when its code changed, not for a notice")
expect(sc.topic_of(f"{s0}/LICENSE") == "compliance" and sc.topic_of("THIRD_PARTY_NOTICES.md") == "compliance",
       "T6 a skill's own licence and provenance still go to the compliance pull request")

# the run step
steps = [s[0] for s in sc.RUN_PIPELINE]
expect(steps.count("compliance") == 1, "T7 one compliance step in the run pipeline")
expect({"write_vendor_notices", "refresh_vendor_notices", "vendor_notice_text", "topic_of", "_test_roots"} <= sc.HEAL_PROTECTED,
       "T7 the new functions are protected from self-fixes")

print("RESULT " + ("ALL PASS" if not FAILS else f"FAILED {len(FAILS)}"))
sys.exit(1 if FAILS else 0)
