"""WP-ECONZ mutations (plan.md 4.2): each new guard of economy.py / background.py removed in a scratch copy of the tree;
a suite must go red for every one (tests/test_hollow_econz.py, tests/test_hollow_economy.py, then
tests/test_hollow_background.py - the first red stops the mutant).

    PYTHONDONTWRITEBYTECODE=1 python3 -B mutate.py <worktree> <scratch dir> [Z1,Z2,...]
"""
import os
import shutil
import subprocess
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
ECO = "sentient/hollow/economy.py"
BGR = "sentient/hollow/background.py"
MUT = {
    "Z1 RELEASE counts only who is left after the device's own work":
        (ECO, '''        held = [(dev, nid) for dev in devs for nid in dev.get("occ") or () if nid]   # (before the work: a device
        for dev in devs:                                                            #  worked to t may let her go
            _work_to(H, hive, dev, self.t, self.t0)                                 #  itself - she is out all the same)
''', '''        for dev in devs:
            _work_to(H, hive, dev, self.t, self.t0)
        held = [(dev, nid) for dev in devs for nid in dev.get("occ") or () if nid]
'''),
    "Z2 the window takes no turns (the power makers read as they stand)":
        (ECO, '''        turns = bool(bt.get("turns")) and H is not None''', '''        turns = False'''),
    "Z3 the stepped devices' turns at the cursor's steps, not every CURSOR_FULL":
        (BGR, '''    n = max(1, min(TURNS_MAX, int(span / CURSOR_FULL + 1e-6))) if held else 1''',
         '''    n = max(1, min(SUB_MAX, int(span / CURSOR_FULL + 0.5))) if held else 1'''),
    "Z4 the cells' snap chosen before the clock's other events (the bug fixed in e09856b)":
        (ECO, """        for d in range(3):
            if self.rel_next[d] is not None and not self.failed[d] and self.band[d] == "release":
                best = min(best, max(t, self.rel_next[d]))
            if self.failed[d] and self.dark_due[d] is not None and self.dark_due[d] > t + T_EPS:
                best = min(best, self.dark_due[d])
            tx = self._cross(d)
            if tx is not None:
                best = min(best, tx)
        # the cells' own events last""", """        # the cells' own events last"""),
    "Z5 RELEASE one device a window (the old per-beat rule)":
        (ECO, '''                self.rel_next[d] = (t + RELEASE_EVERY) if got is not None else None''',
         '''                self.rel_next[d] = (self.t1 + RELEASE_EVERY) if got is not None else None'''),
    "Z6 a dark deck's grace taken at the window's end":
        (ECO, '''        self.dark_due[d] = self.t + DARK_GRACE_H * GAME_HOUR''',
         '''        self.dark_due[d] = max(self.t1, self.t + DARK_GRACE_H * GAME_HOUR)'''),
    "Z7 the trunk's return at the window's end":
        (ECO, '''        return max(_fin(self.lit_t[2], self.t0), _fin(self.fail_t[d], self.t0)) + th''',
         '''        return max(self.t1, max(_fin(self.lit_t[2], self.t0), _fin(self.fail_t[d], self.t0)) + th)'''),
    "Z8 the care kinds kept when the cells run dry":
        (ECO, '''        if self.cells <= 1e-9:
            for d in range(3):
                if self.failed[d] and self.dark[d] > 1e-12:
                    if self.let_go(self._holders(d, care_too=True)):
                        darkened.append(d)''', '''        if False:
            pass'''),
    "Z9 no lit pen past its room (left beside the cold device)":
        (ECO, '''    if best is None and full_ok:
        best = over''', '''    pass'''),
    "Z10 the heat line read once a beat (no crossing within it)":
        (ECO, '''        if self.cold[d] == (w < COMFORT_HEAT):
            return None                                 # (already on the side it is going to)''',
         '''        return None'''),
    "Z11 the settle's makes over the whole beat (no occupant-hours)":
        (ECO, '''                if abs(hrs - n_end * h) > 1e-9:''', '''                if False:'''),
    "Z12 the table blind to a device grown (no count check)":
        (ECO, '''    if tab is not None and hive.get("devices") is tab.devices and len(tab.devices) == tab.n and _ROWS.gen == tab.gen:''',
         '''    if tab is not None and hive.get("devices") is tab.devices and _ROWS.gen == tab.gen:'''),
    "Z13 the caps blind to a device broken (no broken flags)":
        (ECO, '''    if tab.capd is not None and tab.capfp == fp:''', '''    if tab.capd is not None:'''),
    "Z14 the kept table not checked record by record":
        (ECO, '''    if got is not None and got[0] is hive and got[1].fresh(hive) and got[1].same():''',
         '''    if got is not None and got[0] is hive and got[1].fresh(hive):'''),
    "Z15 a device's deck change not seen":
        (ECO, '''            if kind is not None and (dev.get("kind") != kind or dev.get("deck") != deck):''',
         '''            if kind is not None and dev.get("kind") != kind:'''),
    "Z16 a registry row replaced not seen":
        (ECO, '''        for k, rid in self.rows:
            if id(specs.get(k)) != rid:
                return False''', '''        for k, rid in self.rows:
            pass'''),
    "Z17 invalidate() does nothing":
        (ECO, '''    if sc is not None and sc.hive is hive:
        sc.tab = None
        sc.perf = None
    got = _TABS.get(id(hive))
    if forget''', '''    got = _TABS.get(id(hive))
    if forget'''),
    "Z18 the cursor works the stepped devices too":
        (BGR, '''        stepped = _stepped() if LAST.get(hive.get("id"), {}).get("turns") == _t(now) else (lambda dev: False)''',
         '''        stepped = (lambda dev: False)'''),
    "Z19 the levels message without the belts":
        (ECO, '''"resin": frac("resin"), "belt": belt}''', '''"resin": frac("resin")}'''),
    "Z20 the need vector blind to goods in transit":
        (ECO, '''        for res, n in LG.pipeline(hive).items():''', '''        for res, n in {}.items():'''),
    "Z21 the remote tier back at the far cadence":
        (BGR, '''EVERY = dict(EVERY_DESIGN)''', '''EVERY = dict(EVERY_DESIGN, remote=EVERY_DESIGN["far"])'''),
    "Z22 the heat target never read again within the beat":
        (ECO, '''            self.hwant, self.hmade = _heat_want(self.H, self.hive, self.occ, self.t)''', '''            pass'''),
    "Z23 a stepped device's lumps lost (the cells not read back after a turn)":
        (ECO, '''        self.cells = lumen_total(self.hive)
        if self.cells > 1e-9:
            self.dry_t = None
        self._recount(touched)''', '''        self._recount(touched)'''),
    "Z24 the heat target from the beat's landed occupancy (the arrivals ahead counted from its start)":
        (ECO, """        for did in set(self.pin) | set(self.pout):     # (the occupants the heat target and RELEASE's order read: as
            dev = devices.get(did)                     #  the draws count them, each in her old place until her ETA)
            if dev is not None:
                self._set_occ(dev)
""", ""),
    "Z25 a departure ahead not put back in her old place":
        (ECO, """        if pout:
            mgr = self.mgr
            for nid, fl in pout.items():""", """        if False:
            mgr = self.mgr
            for nid, fl in pout.items():"""),
    "Z26 the dark decks' moves leave the heat target as it was":
        (ECO, """            self._rewant(list((self.hive.get("devices") or {}).values()))   # (who went where: the heat target too)
""", ""),
}
SUITES = ("tests/test_hollow_econz.py", "tests/test_hollow_economy.py", "tests/test_hollow_background.py")


def main():
    caught = 0
    n_run = 0
    for name, (rel, a, b) in MUT.items():
        tag = name.split()[0]
        if ONLY and tag not in ONLY:
            continue
        src = open(os.path.join(SRC, rel)).read()
        n = src.count(a)
        if n != 1:
            print("%-70s NOT APPLIED (%d matches)" % (name, n), flush=True)
            continue
        d = os.path.join(OUT, tag)
        if os.path.exists(d):
            shutil.rmtree(d)
        shutil.copytree(SRC, d, ignore=shutil.ignore_patterns(".git", "web", "userdata", "docs", "__pycache__", "*.pyc",
                                                              "node_modules"))
        out = src.replace(a, b)
        if tag == "Z4":                                 # (the clock's other events after the snap is chosen)
            ret = "        return max(t, best), snap"
            assert out.count(ret) == 1
            out = out.replace(ret, a.split("        # the cells' own events last")[0] + ret)
        open(os.path.join(d, rel), "w").write(out)
        n_run += 1
        red = None
        for suite in SUITES:
            r = subprocess.run([sys.executable, "-B", suite], cwd=d, capture_output=True, text=True,
                               env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=900)
            fails = [ln for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
            if r.returncode != 0:
                red = (suite.split("/")[-1], len(fails), fails[0][:110] if fails else (r.stderr or "")[-110:])
                break
        caught += bool(red)
        print("%-70s %s" % (name, ("CAUGHT by %s (%d FAIL): %s" % red) if red else "-- NOT CAUGHT --"), flush=True)
        shutil.rmtree(d)
    print("caught %d of %d" % (caught, n_run), flush=True)


if __name__ == "__main__":
    main()
