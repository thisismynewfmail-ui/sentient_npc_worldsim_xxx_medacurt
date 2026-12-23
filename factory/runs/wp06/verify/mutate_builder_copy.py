"""Mutation runner (WP-06, scratch only): each mutation copies the modules the pure suite needs into its own scratch
root, replaces one exact string in alloc.py (refusing a pattern that is not found), runs the suite there and prints its
FAIL lines.  The repository is only read."""
import os, shutil, subprocess, sys

WT = sys.argv[1]
OUT = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp06-v/mutb"
FILES = ["sentient/__init__.py", "sentient/sim/__init__.py", "sentient/sim/clock.py", "sentient/hollow/__init__.py",
         "sentient/hollow/kindspec.py", "sentient/hollow/alloc.py", "tests/test_hollow_cantor2.py",
         "tests/data/registry47_model.json"]
M = {
    "m01 target_ok out of the need gate": (
        '        if not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)):\n            return False\n'
        '        if c.get("appt"):', '        if c.get("appt"):'),
    "m02 needs not frozen by a tag": (
        "    if not D.tagged:\n        _needs(D, snap, budget, moves, moved)", "    _needs(D, snap, budget, moves, moved)"),
    "m03 rested-lite out of the relaxation": (
        "            m |= base & ~stops & self._rl & ~self.sleep", "            m |= base & ~stops & ~self.sleep"),
    "m04 the Heart relaxed by a lumen debt": (
        'and "flow" not in kd.makes\n        if relax:', '\n        if relax:'),
    "m05 relaxation while a tag lasts": (
        "        if not self.tagged:\n            for flag, on in", "        if True:\n            for flag, on in"),
    "m06 'to crowned labour' back": (
        '"strike": {"kinds": ("lung",), "fit": 0.35, "max": 2},',
        '"strike": {"kinds": ("lung",), "fit": 0.35, "max": 2, "to": ("stepmill",)},'),
    "m07 clauses interned by equality": (
        "        key = (path, op, tuple(_tkey(v) for v in value) if isinstance(value, tuple) else _tkey(value))",
        "        key = (path, op, value)"),
    "m08 no recovery reserve": (
        "        if not short and counted(plan.kinds[k]) and releases + 1 > free_rec:", "        if False:"),
    "m09 no 2-gh rule": (
        '        if need and self.now - _num(c.get("moved_t"), _NEVER) < RECENT_H * GAME_HOUR:', "        if False:"),
    "m10 F-10 confidence ignored": ("        if v is None or conf < CONF_MIN:", "        if v is None:"),
    "m11 stops out of the gate": (
        "        m = base & ev.mask(kd.entry) & ~stops", "        m = base & ev.mask(kd.entry)"),
    "m12 rest kinds not filtered by exposure": (
        "            out = self._rest_for[key] = tuple(r for r in self.rest if exposure_le(self.kinds[r].profile, src))",
        '            out = self._rest_for[key] = tuple(self.rest) + ("stepmill",)'),
    "m13 a fake swap accepted while tagged": (
        '            if out is None or out.get("kind") != k or out.get("st") not in ("sess", "done") \\\n'
        '                    or (dev is not None and out.get("dev") != dev.get("id")):\n                continue',
        "            pass"),
    "m14 exits to working kinds while tagged": ("    return not (D.tagged and kd.work)", "    return True"),
    "m15 shift number off the game clock": (
        "    return int(math.floor((_num(now, 0.0) / GAME_HOUR + DAY0_H) / SHIFT_H))",
        "    return int(math.floor(_num(now, 0.0) / GAME_HOUR / SHIFT_H))"),
    "m16 tagged shift targets uncapped": ("            out[k] = min(out[k], len(last))", "            pass"),
    "m17 pool fill while tagged": ("        if len(working) < tgt and not tagged:", "        if len(working) < tgt:"),
    "m18 a woman past end_t still in session": (
        '            if c.get("st") == "sess" and (c.get("ask") == "done" or _num(c.get("end_t"), self.now + 1.0) '
        '<= self.now):', "            if False:"),
    "m19 re-assignment ignores min_h": (
        '        if not D.free.get(k) or D.now - _num(c.get("since"), _NEVER) < plan.kinds[k].min_h * GAME_HOUR:',
        "        if not D.free.get(k):"),
    "m20 place_one working kinds while tagged": (
        "        if D.tagged and kd.work:\n            continue", "        if False:\n            continue"),
    "m21 re-assignment drops end_t": (
        'moves.append(Move(nid, dest, k, "reassign:" + k, 1, (k,), via, _fin(c.get("end_t"))))',
        'moves.append(Move(nid, dest, k, "reassign:" + k, 1, (k,), via, None))'),
    "m22 the Maw wanted": ('                       and "intake" not in (g("hooks") or ()))',
                           "                       and True)"),
    "m23 renewal spends a mover": (
        '            dest, via = c.get("dev"), None          # (her session renewed at her own device: no mover)',
        '            dest, via = c.get("dev"), "world"'),
}
only = sys.argv[2:] or list(M)
for name in only:
    old, new = M[name]
    root = os.path.join(OUT, name.split()[0])
    shutil.rmtree(root, ignore_errors=True)
    for f in FILES:
        os.makedirs(os.path.dirname(os.path.join(root, f)), exist_ok=True)
        shutil.copy(os.path.join(WT, f), os.path.join(root, f))
    shutil.copytree(os.path.join(WT, "sentient/hollow/kspec"), os.path.join(root, "sentient/hollow/kspec"))
    p = os.path.join(root, "sentient/hollow/alloc.py")
    s = open(p).read()
    if s.count(old) != 1:
        print("%-44s NOT APPLIED (%d matches)" % (name, s.count(old)))
        continue
    open(p, "w").write(s.replace(old, new))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-B", "tests/test_hollow_cantor2.py", "--pure"], cwd=root, env=env,
                       capture_output=True, text=True, timeout=300)
    fails = [l[5:105] for l in r.stdout.splitlines() if l.startswith("FAIL")]
    if not fails and (r.returncode != 0 or "0 failure(s)" not in r.stdout):
        print("%-44s BROKEN RUN rc=%s %s" % (name, r.returncode, r.stderr.strip().splitlines()[-1:]))
        continue
    print("%-44s %s" % (name, ("CAUGHT %d: %s" % (len(fails), fails[0])) if fails else "SURVIVED"))
