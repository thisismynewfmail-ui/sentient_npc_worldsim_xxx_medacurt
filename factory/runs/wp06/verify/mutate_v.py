"""Mutation runner (WP-06, scratch only): each mutation copies the modules the pure suite needs into its own scratch
root, replaces one exact string in alloc.py (refusing a pattern that is not found), runs the suite there and prints its
FAIL lines.  The repository is only read."""
import os, shutil, subprocess, sys

WT = sys.argv[1]
OUT = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp06-v/mut"
FILES = ["sentient/__init__.py", "sentient/sim/__init__.py", "sentient/sim/clock.py", "sentient/hollow/__init__.py",
         "sentient/hollow/kindspec.py", "sentient/hollow/alloc.py", "tests/test_hollow_cantor2.py",
         "tests/data/registry47_model.json"]
M = {
    "v01 rosters keep a minor (target_ok out of _keep)": (
        '    if not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)):\n        return False\n    return not D.barred(c, kd)',
        '    return not D.barred(c, kd)'),
    "v02 a held minor not let go": (
        '                out.append((3, nid, (), "not ours", c))           # (never kept: let go)',
        '                pass'),
    "v03 appointments without target_ok": (
        "        if c is None or nid in moved or not target_ok(c.get(\"sex\"), c.get(\"age\"), c.get(\"alive\", True)):",
        "        if c is None or nid in moved:"),
    "v04 place_one without target_ok": (
        '    if not isinstance(c, dict) or not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)):\n        return None',
        '    if not isinstance(c, dict):\n        return None'),
    "v05 check_answers ignores harsher profiles": (
        "                if not exposure_le(dk.profile, sp):", "                if False:"),
    "v06 relaxed apt not floored": ("            if relax and a < APT_FLOOR:\n                a = APT_FLOOR\n            if noted[i]:",
                                    "            if noted[i]:"),
    "v07 needs staff shift kinds while the rosters run": (
        "        if not (kd.wantable or (shifts and kd.shift and kd.holds and kd.slots > 0)):\n            continue\n        live[k] = w",
        "        if not (kd.wantable or (kd.shift and kd.holds and kd.slots > 0)):\n            continue\n        live[k] = w"),
    "v08 off group for every kind": ("        base = self.elig | (self.off if kd.light and not kd.draw else 0)",
                                     "        base = self.elig | self.off"),
    "v09 no stay factor": ("            if done_k[i] == key:\n                a *= STAY", "            if done_k[i] == key:\n                a *= 1.0"),
    "v10 bars ignored": ("        return any(_num(notes.get(b), _NEVER) > self.now for b in kd.bars)", "        return False"),
    "v11 rested-lite energy 0.4": ('RESTED_LITE = [["body.energy", ">=", 0.5]', 'RESTED_LITE = [["body.energy", ">=", 0.4]'),
    "v12 staleness ignored": ("        return t is not None and t > 0 and t >= self.now - self.stale_days * GAME_DAY",
                              "        return t is not None and t > 0"),
    "v13 exits skip the working full gate": ("            if not _work_ok(D, kd, c, ctx):\n                continue\n        dest = D.place(c, k)",
                                             "            pass\n        dest = D.place(c, k)"),
    "v14 appointments skip the full gate": ("        if kd is None or not _work_ok(D, kd, c, D.ctx(c)):",
                                            "        if kd is None:"),
    "v15 rosters working group not checked rested": ("            if _rested_for(D, c, kd):\n                ready.append(nid)",
                                                     "            ready.append(nid)"),
    "v16 sleeping group relaxed": ("            m |= base & ~stops & self._rl & ~self.sleep", "            m |= (base | self.sleep) & ~stops & self._rl"),
    "v17 renewal while the device is jammed": ("        self.renew_k = [c.get(\"kind\") if c.get(\"st\") == \"done\" and _usable(D.dev_by_id.get(c.get(\"dev\")) or",
                                               "        self.renew_k = [c.get(\"kind\") if c.get(\"st\") == \"done\" and (lambda d: True)(D.dev_by_id.get(c.get(\"dev\")) or"),
    "v18 move cost ignored": ("            return 1.0 if h is not None and (dk, h) in halls else 1.0 - MOVE_COST[1]\n        return far",
                              "            return 1.0\n        return 1.0"),
    "v19 recovery reserve initial check off": ("    if free_rec < releases:\n        short = True\n        make_short()",
                                               "    if False:\n        short = True\n        make_short()"),
    "v20 rest_for allows crowned": ("        self.rest = tuple(rest)", "        self.rest = tuple(rest) + ('stepmill',)"),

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
