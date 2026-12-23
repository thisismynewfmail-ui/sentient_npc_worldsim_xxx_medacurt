"""Mutations in memory of source copies: each must make tests/test_hollow_nopreg.py fail."""
import os, shutil, subprocess, sys
W = os.getcwd(); X = sys.argv[1]
M = [("sentient/hollow/__init__.py", "return not preg and target_ok", "return target_ok"),
 ("sentient/hollow/__init__.py", "return takeable(npcs.index.get(nid)) and takeable(npcs.load_record(nid))", "return takeable(npcs.index.get(nid))"),
 ("sentient/hollow/ufo.py", "        if not takeable_id(mgr, nid): ", "        if False: "),
 ("sentient/hollow/ufo.py", "        if not takeable(n):", "        if False:"),
 ("sentient/hollow/ufo.py", "if not takeable(n) or is_hollow(n):", "if is_hollow(n):"),
 ("sentient/hollow/ufo.py", "self._still_ok(u, nid) and takeable_id(mgr, nid):", "self._still_ok(u, nid):"),
 ("sentient/hollow/ufo.py", "            if not takeable(o):", "            if False:"),
 ("sentient/hollow/ufo.py", "if takeable_id(mgr, nid) and self.H.abduct_record", "if self.H.abduct_record"),
 ("sentient/hollow/cantor.py", "if takeable_id(mgr, got[1]):", "if True:"),
 ("sentient/hollow/devices.py", "        if not takeable_id(mgr, entry[\"id\"]):", "        if False:"),
 ("sentient/hollow/devices.py", "and target_ok(n.sex, n.age, n.alive) and not takeable(n):", "and False:"),
 ("sentient/hollow/devices.py", "if not old and not (takeable(sm) and takeable(rec)):", "if False:"),
 ("sentient/hollow/manager.py", "                if bp:\n", "                if False:\n")]
for f in ("sentient", "tests", "web/js/hollow"):
    if not os.path.exists(os.path.join(X, f)): shutil.copytree(os.path.join(W, f), os.path.join(X, f))
for i, (f, a, b) in enumerate(M):
    p = os.path.join(X, f); s = open(p, encoding="utf-8").read()
    if s.count(a) != 1: print(i, "COUNT", s.count(a), a); continue
    open(p, "w", encoding="utf-8").write(s.replace(a, b))
    r = subprocess.run([sys.executable, "-B", "tests/test_hollow_nopreg.py"], cwd=X, capture_output=True, text=True)
    open(p, "w", encoding="utf-8").write(s)
    print(i, "CAUGHT" if r.returncode else "MISSED", r.stdout.count("\nFAIL"), a.strip()[:60], flush=True)
