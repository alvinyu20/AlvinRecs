"""Everything that must pass before a push:  python3 check/run.py [--quick]     (--quick skips the page tests, about 3 minutes)"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def step(name, *cmd, cwd=ROOT):
    print(f"\n== {name}", flush=True)
    if subprocess.run([sys.executable, *cmd], cwd=cwd).returncode: bad.append(name)
step("fact checker works", "check/test_facts.py"); step("facts", "check/facts.py"); step("build", "assemble.py", cwd=ROOT + "/scripts")
print("\n== lists"); L = json.load(open(ROOT + "/data/last_run.json")); A = json.load(open(ROOT + "/data/all_ranked.json")); G = json.load(open(ROOT + "/data/recs.json"))
prob = [f"{k} has {len(v)} picks" for k, v in A.items() if len(v) < 50] + L["warnings"] + [f"short: {k}" for k in L["short"]]
for k, v in A.items():
    t = [p["t"] for p in v]; prob += [f"{k}: {x} is listed twice" for x in {x for x in t if t.count(x) > 1}]
seen = {}
for k in ("switch", "ios", "other"):
    for p in A[k]: prob += [f"{p['t']} is in both {seen[p['t']]} and {k}"] if p["t"] in seen and (seen[p["t"]], k) != ("switch", "ios") else []; seen[p["t"]] = k      # Switch and iOS share games, and facts.py checks which
print("\n".join(prob) or "all lists complete, no duplicates, no warnings"); bad += ["lists"] if prob else []
if "--quick" not in sys.argv: step("page", "check/page_test.py")
print("\n" + ("DO NOT PUSH. Failed: " + ", ".join(bad) if bad else "All checks passed, safe to push.")); sys.exit(bool(bad))
