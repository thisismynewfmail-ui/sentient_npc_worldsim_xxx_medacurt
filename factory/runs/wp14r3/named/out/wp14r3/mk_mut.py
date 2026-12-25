import os, shutil, sys, subprocess
W, O = sys.argv[1:3]
M = {
 "merge": [('                if bp is None:\n                    continue\n', '                if bp is None:\n                    bp = {"due": ev["t"], "t0": 0.0, "father": None}\n')],
 "birthax": [('if (self.index.get(ev["mother"]) or {}).get("ax") and self._birth_held(ev):', 'if False:')],
 "waitsax": [('return bool((self.index.get(n.id) or {}).get("ax")) or not', 'return not')],
 "heldax": [('(not sm.get("ax") and self.clear_of_hives(', '(self.clear_of_hives(')],
 "bothlocks": [('                if bp is None:\n                    continue\n', '                if bp is None:\n                    bp = {"due": ev["t"], "t0": 0.0, "father": None}\n'),
               ('if (self.index.get(ev["mother"]) or {}).get("ax") and self._birth_held(ev):', 'if False:'),
               ('            if self._birth_held(ev):\n', '            if ev["mother"] in self.active and self._birth_held(ev):\n')],
 "outpad": [('(not sm.get("ax") and self.clear_of_hives(sm.get("pos") if sm.get("pos_valid") else None))', '(not sm.get("ax"))')],
 "sync": [('        sm["preg"] = dict(n.body.pregnant) if n.body.pregnant else None\n', '')],
 "record": [('                mrec["body"]["pregnant"] = None\n', '                pass\n')],
 "padplace": [('            clear = self.clear_of_hives(m.pos)', '            clear = HROUTE.minor_hive(self.s.hollow, m.pos, pad=0.0) is None')],
 "home": [('self.activate(nid, at=list(m.pos) if clear else None)', 'self.activate(nid)')],
}
for k, reps in M.items():
    d = os.path.join(O, "mut", k)
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    subprocess.check_call("git -C %s archive HEAD | tar x -C %s" % (W, d), shell=True)
    shutil.copy(W + "/tests/test_hollow_town_watch.py", d + "/tests/")
    p = d + "/sentient/sim/npcs.py"; s = open(p, encoding="utf-8").read()
    for a, b in reps:
        assert s.count(a) == 1, (k, s.count(a), a); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
d = os.path.join(O, "base")
shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
subprocess.check_call("git -C %s archive factory-next | tar x -C %s" % (W, d), shell=True)
shutil.copy(W + "/tests/test_hollow_town_watch.py", d + "/tests/")
print("made", list(M))
