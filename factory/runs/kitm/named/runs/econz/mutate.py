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
        (ECO, '''                    if self.let_go(self._holders(d, care_too=True), order=True):
                        darkened.append(d)
                    if self.cold[d]:
                        self.let_out_cold(d)            # (a spring-held ward's women: no lamp left for its warmth)''',
         '''                    if self.cold[d]:
                        self.let_out_cold(d)            # (a spring-held ward's women: no lamp left for its warmth)'''),
    "Z9 no lit pen past its room (left beside the cold device)":
        (ECO, '''    if best is None and full_ok:
        best = over''', '''    pass'''),
    "Z10 the heat line read once a beat (no crossing within it)":
        (ECO, '''        if self.cold[d] == (w < COMFORT_HEAT):
            return None                                 # (already on the side it is going to)''',
         '''        return None'''),
    "Z11 the makes no v1 code makes over the whole beat (no window: made() by the beat's end)":
        (ECO, '''            if win is not None and win.dtc > 0:
                q = made_over(H, hive, dev, sp, res, occ, h, win)''', '''            if False:
                q = made_over(H, hive, dev, sp, res, occ, h, win)'''),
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
    "Z15b a device's deck change not seen (the one-pass check's pairs)":
        (ECO, '''_KIND_DECK = operator.itemgetter("kind", "deck")''', '''_KIND_DECK = operator.itemgetter("kind", "kind")'''),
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
        (BGR, '''        turned = _turned(hive) if LAST.get(hive.get("id"), {}).get("turns") == _t(now) else ()''',
         '''        turned = ()'''),
    "Z19 the levels message without the belts":
        (ECO, '''"resin": frac("resin"), "belt": belt}''', '''"resin": frac("resin")}'''),
    "Z20 the need vector blind to goods in transit":
        (ECO, '''        for res, n in LG.pipeline(hive).items():''', '''        for res, n in {}.items():'''),
    "Z21 the remote tier back at the far cadence":
        (BGR, '''EVERY = dict(EVERY_DESIGN)''', '''EVERY = dict(EVERY_DESIGN, remote=EVERY_DESIGN["far"])'''),
    "Z22 the heat target never read again within the beat":
        (ECO, '''        if hit:
            self._hsum()''', '''        if False:
            self._hsum()'''),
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
    # ---- the repair's guards (after the verifier's FAIL)
    "Z27 SHED's way back up at 0.3 (no hysteresis: the band chatter)":
        (ECO, 'BAND_UPAT = {"full": 1.0, "dim": 0.6, "shed": DIM_BACK, "release": 0.15}',
         'BAND_UPAT = {"full": 1.0, "dim": 0.6, "shed": 0.3, "release": 0.15}'),
    "Z28 a window's band read from its bank alone (the hysteresis lost at every beat's start)":
        (ECO, '        self.band = ["failed" if self.failed[d] else held_band(pw["band"][d], self.bank[d]) for d in range(3)]',
         '        self.band = ["failed" if self.failed[d] else band_of(self.bank[d]) for d in range(3)]'),
    "Z29 the window never lets a cold spring-held ward's women out (the dark decks' pass alone)":
        (ECO, "                    if self.cold[d]:\n                        self.let_out_cold(d)            # (a spring-held ward's women: no lamp left for its warmth)",
         '                    pass'),
    "Z30 the dark decks' pass lets out care kinds only (a comfort ward keeps her in the cold)":
        (ECO, '                if fed[d0] or not (sp.get("care") or (_comfort(sp) and (cold is None or cold[d0]))):',
         '                if fed[d0] or not sp.get("care"):'),
    "Z31 the dark decks' pass lets a comfort ward's women out in warm halls too":
        (ECO, '                if fed[d0] or not (sp.get("care") or (_comfort(sp) and (cold is None or cold[d0]))):',
         '                if fed[d0] or not (sp.get("care") or _comfort(sp)):'),
    "Z32 a woman set down in the world on a dark deck gets no Keeper's order":
        (ECO, '    pen = _lit_pen(hive, dark, full_ok=True)\n    if pen is None:\n        return None\n    orders = hive.get("orders")',
         '    return None\n    orders = hive.get("orders")'),
    "Z33 the stocks' demand by the beat's end for all of it (no window)":
        (ECO, '                if win is None:\n                    if idle:\n                        continue',
         '                if True:\n                    if idle:\n                        continue'),
    'Z34 the busy hours blind to the band (a shed kind eats while idle)':
        (ECO, '        ev = [(t, 0, not f and not (shed_idle and b in ("shed", "release"))) for t, b, f in self.btl[d]]',
         '        ev = [(t, 0, True) for t, b, f in self.btl[d]]'),
    "Z34b the busy hours' quiet path blind to an idle band (a shed kind eats a whole idle beat)":
        (ECO, '''            return n_end * self.dtc / GAME_HOUR if not f and not (shed_idle and b in ("shed", "release")) else 0.0''',
         '''            return n_end * self.dtc / GAME_HOUR'''),
    "Z35 the care draws' heads at the beat's end (gel, drinking water)":
        (ECO, '    if win is None or not win.flows:\n        out = (held * h, fed * h, loose * h)',
         '    if True:\n        out = (held * h, fed * h, loose * h)'),
    'Z36 the kept tables keep every dropped hive (no prune)':
        (ECO, '    if _REFS is None:\n        return\n    ents = [(_PROBE, ({}, None))]',
         '    if True:\n        return\n    ents = [(_PROBE, ({}, None))]'),
    "Z37 the heat target's consumers never re-read (only the makers)":
        (ECO, '                x = self._need_of(dev, sp)\n                self.hneed[did] = (d, sp, x)',
         '                x = old\n                self.hneed[did] = (d, sp, x)'),
    'Z38 the care reserve never read again within the window':
        (ECO, '        if any(dev.get("id") in self.care_ids for dev in devs):\n            self.reserve = self._reserve()',
         '        if False:\n            self.reserve = self._reserve()'),
    "Z39 the kept table's check blind to a kind or deck changed in place":
        (ECO, '                return list(map(_KIND_DECK, vals)) == self.kd',
         '                return True'),
    # ---- the second repair (re-verifier's findings A, B, C)
    "Z40 the prune's threshold one above a cache-only hive's (a hive held once loses its table)":
        (ECO, '        elif n <= base:\n            _TABS.pop(key, None)',
         '        elif n <= base + 1:\n            _TABS.pop(key, None)'),
    "Z41 the stored lines' makes over the whole beat (out() by the beat's end)":
        (ECO, '        elif over:\n            m_h = sum(made_over(', '        elif False:\n            m_h = sum(made_over('),
    "Z42 the cisterns' inflow over the whole beat":
        (ECO, '        if over:\n            inflow += made_over(', '        if False:\n            inflow += made_over('),
    "Z43 the work hours blind to who came and went (her place's count as the beat ends for all of it)":
        (ECO, '        fl = self._flow_index().get(dev_id)\n        if not fl:\n            return n_end * self.pf_hours(d, mode)',
         '        fl = self._flow_index().get(dev_id)\n        if True:\n            return n_end * self.pf_hours(d, mode)'),
    "Z44 the power factor blind to SHED's idle (a shed-1 maker makes on in SHED)":
        (ECO, '        if failed or (mode == 2 and band in ("shed", "release")):\n            return 0.0',
         '        if failed:\n            return 0.0'),
    "Z45 the power factor 1 under FULL too (DIM's bank / 0.6 never read)":
        (ECO, '        if band == "full":\n            return y - x\n        span = tb - ta',
         '        if True:\n            return y - x\n        span = tb - ta'),
    "Z46 the power factor at a stretch's start (the bank's fall within it ignored)":
        (ECO, '        return (y - x) * clamp((ba + k * (x - ta) + ba + k * (y - ta)) * 0.5 / 0.6)',
         '        return (y - x) * clamp(ba / 0.6)'),
    "Z47 a place emptied within the beat by the row's bare units (her own units unread)":
        (ECO, '    n0 = len(occ0.get(did) or ())\n    if n0:', '    n0 = 0\n    if n0:'),
    "Z48 the window's start occupancy taken after the beat's landings (a move still ahead already out)":
        (ECO, '        self.occ0 = dict(self.occ)', '        self.occ0 = dict(occ or {})'),
    "Z49 a care kind's make by its bank (power_factor's care rule lost in the window)":
        (ECO, '    if sp["care"]:\n        return 1\n    es = eff_shed(hive, sp)', '    if False:\n        return 1\n    es = eff_shed(hive, sp)'),
    "Z50 the dry time at a window's end never recorded":
        (ECO, '            if snap is None and self.dry_t is None and c0 > 1e-9 >= self.cells:',
         '            if False and snap is None and self.dry_t is None and c0 > 1e-9 >= self.cells:'),
    "Z51 the care kinds' let-go at the dry time gives a woman in the world no order (re-verifier R1)":
        (ECO, '                if order and mgr is not None and nid in mgr.active:',
         '                if False and order and mgr is not None and nid in mgr.active:'),
    "Z52 let_out_cold lets out every holder that needs no power, not only comfort kinds (R2)":
        (ECO, '''                if sp["holds"] and not sp["needs_power"] and _comfort(sp) and any(dev.get("occ") or ())]''',
         '''                if sp["holds"] and not sp["needs_power"] and any(dev.get("occ") or ())]'''),
    "Z54 the window's care reserve from the devices as they stand after the beat's landings (her care from its start)":
        (ECO, '        return RESERVE_H * sum(_care_load(self.hive, worst=True, occ=self.occ)) / CELL_E',
         '        return care_reserve(self.hive)'),
    "Z53 a full lit pen refused for the dark order (_pen_order without full_ok, R3)":
        (ECO, '''    pen = _lit_pen(hive, dark, full_ok=True)
    if pen is None:
        return None
    orders = hive.get("orders")''', '''    pen = _lit_pen(hive, dark, full_ok=False)
    if pen is None:
        return None
    orders = hive.get("orders")'''),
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
