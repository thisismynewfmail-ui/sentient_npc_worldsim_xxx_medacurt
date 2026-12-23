"""WP-15 repair: every guard mutation in one run - the builder's 19 (M*), the verifier's 18 (V*) with their patterns
moved to the repaired code, and the repair's own (R*).  Each bends one line of sentient/hollow/logistics.py in a
scratch copy of the tree; tests/test_hollow_logistics.py must go red (a hang past 60 s or a run past 2 GB counts
as red).
    PYTHONDONTWRITEBYTECODE=1 python3 -B mutate2.py <worktree> <scratch dir>"""
import os, resource, shutil, subprocess, sys
MEM = 2 << 30                   # (a mutation that runs away is stopped at 2 GB: MemoryError counts as red)
SRC = sys.argv[1]; M = sys.argv[2]
MUT = {
 # ---- the builder's (runs/wp15/mutate.py); M13, M17, M19 moved to the repaired code
 "M1 the mirror writes over a changed chest": ("            if cur != mir:\n                missing += self._book(",
                                               "            if False:\n                missing += self._book("),
 "M2 the loot alarm unthrottled": ("        if tt - self._loot_t.get(hid, -1e18) < LOOT_EVERY:\n            return False",
                                   "        if False:\n            return False"),
 "M3 shown and taken stocks ignore their reserve": ("    return max(0.0, ECO.stock_of(hive, res) - ECO.reserve_of(hive, res))",
                                                    "    return max(0.0, ECO.stock_of(hive, res))"),
 "M4 a care debt no bar": ("    if _fin((hive[\"eco\"].get(\"debt\") or {}).get(res), 0.0) > 0:\n        return 0.0\n    return max(",
                           "    if False:\n        return 0.0\n    return max("),
 "M5 belts ignore torque": ("    if tq < BELT_RUN:\n        return 0.0", "    if False:\n        return 0.0"),
 "M6 capsules ignore pneuma": ("            if ECO.level(hive, \"pneuma\") >= PNEUMA_RUN:\n                lg[\"haul\"][d] = 0.0\n                if lung is None:",
                               "            if True:\n                lg[\"haul\"][d] = 0.0\n                if lung is None:"),
 "M7 every gullet is home at once": ("    if d == 0:\n        arrive(hive, b, \"goods\")\n        return",
                                     "    if True:\n        arrive(hive, b, \"goods\")\n        return"),
 "M8 the loot alarm past the one door": ("            ok = AL.raise_alarm(self.H, hive, \"loot\", LOOT_LEVEL, by, pos=(cell[0] + 0.5, cell[1] + 0.5, cell[2] + 0.5))",
                                         "            hive[\"alarm\"] = hive.get(\"alarm\", 0.0) + LOOT_LEVEL\n            ok = True"),
 "M9 the hoard forgets identity": ("isinstance(s, dict) and isinstance(s.get(\"k\"), str) and same_kind(s, it)",
                                   "isinstance(s, dict) and s.get(\"k\") == it[\"k\"]"),
 "M10 a v1 hive's store takes the v2 path": ("        if is_v2(hive):\n            hoard_add(hive, left, \"store\")\n            return",
                                             "        if True:\n            hoard_add(hive, left, \"store\")\n            return"),
 "M11 unseen hauling while the player watches": ("            if watched:\n                continue                            # (the Drones' haul",
                                                 "            if False:\n                continue                            # (the Drones' haul"),
 "M12 trays never empty out of sight": ("            if not runs and (watched or now - since < TRAY_H_KIND.get(dev.get(\"kind\"), TRAY_H) * GAME_HOUR):",
                                        "            if not runs:"),
 "M13 the open chest written (no stale offer)": ("            if not over and (not steady or cell == opened):",
                                                 "            if not over and not steady:"),
 "M14 a broken vault spills nothing": ("                if lg[\"shown\"][i]:\n                    missing += self._book(hive, i, (x, y, z), {}, lg[\"shown\"][i])",
                                       "                if False:\n                    missing += self._book(hive, i, (x, y, z), {}, lg[\"shown\"][i])"),
 "M15 the router keeps no identity": ("        for f in (\"owner\", \"from\"):\n            if f in part:\n                rec[f] = part[f]",
                                      "        pass"),
 "M16 fluids ride trays": ("RIDES = tuple(r for r in K.STOCKS if r not in COUNTERS and r not in FLUIDS)",
                           "RIDES = tuple(r for r in K.STOCKS if r not in COUNTERS)"),
 "M17 pneuma worn down with no Lung built": ("                if lung and ECO.draw_line(hive, \"pneuma\", CRATE_PNEUMA) < CRATE_PNEUMA - 1e-9:",
                                             "                if ECO.draw_line(hive, \"pneuma\", CRATE_PNEUMA) < CRATE_PNEUMA - 1e-9:"),
 "M18 a v2 store banks at once": ("        if is_v2(hive):\n            hoard_add(hive, left, \"store\")\n            return",
                                  "        if is_v2(hive):\n            _receive(hive, left, \"store\")\n            return"),
 "M19 no cap on a beat's crates": ("        while t <= now + 1e-9 and not _empty(b) and crates < CRATES_BEAT:",
                                   "        while t <= now + 1e-9 and not _empty(b):"),
 # ---- the verifier's (runs/wp15/verify/vmutate.py); V7 moved to the repaired code
 "V1 reconcile debits the hoard by key, not identity": (
     "got = _hoard_pop(hive, lambda st, j: _sig(st) == sig, n)",
     "got = _hoard_pop(hive, lambda st, j: st.get(\"k\") == it[\"k\"], n)"),
 "V2 a player's food gift goes to the hoard": ("        if gut and klass(it) == \"food\":", "        if False:"),
 "V3 every swallowed item is home at once (deck 1)": (
     "d = self._gullet_deck(hive, x, y, z) if bid == GULLET else 1", "d = 1"),
 "V4 the player never watches": (
     "return math.hypot(hive[\"x\"] - p[0], hive[\"z\"] - p[2]) < self.watch_r(hive) + pad", "return False"),
 "V5 capsules arrive before their ride": ("            if c[\"eta\"] <= now + 1e-9:", "            if True:"),
 "V6 no last reconcile when the player leaves": (
     "        elif self._mir_near.pop(hid, False):\n            self.reconcile(hive)",
     "        elif False:\n            self.reconcile(hive)"),
 "V7 no immediate pass when the hoard changes": (
     "(self._open_changed(hive) or _st(hive).get(\"dirty\")", "(self._open_changed(hive) or False"),
 "V8 router-moved goods taken twice (no unroute)": (
     "                if got < n:\n                    self._unroute(hive, it, n - got)",
     "                if False:\n                    self._unroute(hive, it, n - got)"),
 "V9 hoard_add drops the owner": (
     "        if owner is not None and \"owner\" not in it:\n            it[\"owner\"] = owner",
     "        if False:\n            it[\"owner\"] = owner"),
 "V10 the pipeline forgets the capsules": (
     "bundles = list(lg[\"line\"]) + list(lg[\"gullet\"]) + [c[\"goods\"] for c in lg[\"fly\"]]",
     "bundles = list(lg[\"line\"]) + list(lg[\"gullet\"])"),
 "V11 a poison that heals counts as medicine": (
     "if any(f in HEAL_FX for f in fx) and \"poison\" not in fx:", "if any(f in HEAL_FX for f in fx):"),
 "V12 geodes shown as plain gems": (
     "out.append(I.make(key, k, geode=1) if res == \"geodes\" else I.make(key, k))", "out.append(I.make(key, k))"),
 "V13 a product from a hoard chest debits its stock": (
     "res = pr[0] if pr is not None and pr[0] in keys else None", "res = pr[0] if pr is not None else None"),
 "V14 kept stacks cost the router nothing": (
     "            budget -= min(n, budget)\n            continue", "            continue"),
 "V15 the mirror writes far from the Vault Hall": (
     "        hid = hive.get(\"id\")\n        if self._near_hall(hive):", "        hid = hive.get(\"id\")\n        if True:"),
 "V16 the loot alarm level 10x": ("LOOT_LEVEL = 0.03", "LOOT_LEVEL = 0.3"),
 "V17 a care debt does not hide stones": (
     "        if _fin((hive[\"eco\"].get(\"debt\") or {}).get(res), 0.0) > 0:\n            return []",
     "        if False:\n            return []"),
 "V18 the open chest is not even reconciled": (
     "            if cur != mir:\n                missing += self._book(hive, i, (x, y, z), cur, mir)",
     "            if cur != mir and (x, y, z) != opened:\n                missing += self._book(hive, i, (x, y, z), cur, mir)"),
 # ---- the repair's guards
 "R1 a take reaches under the reserve (care draw)": (
     "    got = ECO.draw(hive, res, amount)\n    if amount - got > 1e-9:",
     "    got = ECO.draw(hive, res, amount)\n    if amount - got > 1e-9:\n        got += ECO.draw(hive, res, min(amount - got, ECO.stock_of(hive, res)), care=True)\n    if False:"),
 "R2 a stale offer is never taken back": ("            over = any(n > ws.get(s, 0) for s, n in cur.items())",
                                          "            over = False"),
 "R3 no at-once pass when a shown stock falls": ("                                                  or self._dropped(hive)):",
                                                 "                                                  or False):"),
 "R4 the open chest's take waits for the 5-s pass": ("(self._open_changed(hive) or _st(hive).get(\"dirty\")",
                                                     "(False or _st(hive).get(\"dirty\")"),
 "R5 the open chest's window not sent again": ("            if cell == opened:\n                self._show_open()",
                                               "            if False:\n                self._show_open()"),
 "R6 a person's stone is a product": ("        if it.get(\"owner\") is not None or it.get(\"from\") is not None:\n            return None",
                                      "        if False:\n            return None"),
 "R7 the post sends every crate at once (no cadence)": ("            t += trip\n", "            t += 0.0\n"),
 "R8 the post launches before the goods were seen": ("        t = max(t0, gw if gw is not None and gw <= now else now)",
                                                     "        t = t0"),
 "R9 the sweeps worked out every tick": ("        if g is not None and g[0] == key:\n            return g",
                                         "        if False:\n            return g"),
 "R10 the gather drops the sweep test (box only)": ("                if (px - cx) ** 2 + (py - cy) ** 2 + (pz - cz) ** 2 <= r2:",
                                                    "                if True:"),
 "R11 hoard_add unbounded (a caller's junk count)": ("        it[\"n\"] = int(min(_fin(it.get(\"n\"), 1), UNITS_MAX, Q_MAX * max(1, maxs)))",
                                                     "        it[\"n\"] = int(_fin(it.get(\"n\"), 1))"),
 "R12 the mix cut one stone a loop (no closed form)": ("        _level(m, tot - have)                       # (the commonest goes first)",
                                                       "        while sum(m.values()) > have:\n            k_ = max(m, key=lambda x: (m[x], x))\n            m[k_] -= 1\n            if m[k_] <= 0:\n                m.pop(k_)"),
 "R13 a closed chest's last change not read": ("            cells.append(last)                      # (closed since the last tick: read once more)",
                                               "            pass"),
}
src = open(os.path.join(SRC, "sentient/hollow/logistics.py")).read()
missed, bad = [], []
for name, (a, b) in MUT.items():
    d = os.path.join(M, name.split()[0])
    if os.path.exists(d):
        shutil.rmtree(d)
    if src.count(a) != 1:
        print("%-52s -- PATTERN %d TIMES --" % (name, src.count(a)))
        bad.append(name)
        continue
    shutil.copytree(SRC, d, ignore=shutil.ignore_patterns(".git", "web", "userdata", "docs", "__pycache__", "*.pyc",
                                                          "node_modules"))
    open(os.path.join(d, "sentient/hollow/logistics.py"), "w").write(src.replace(a, b))
    try:
        r = subprocess.run([sys.executable, "-B", "tests/test_hollow_logistics.py"], cwd=d, capture_output=True,
                           text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=60,
                           preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (MEM, MEM)))
        rc, out = r.returncode, r.stdout
    except subprocess.TimeoutExpired:
        rc, out = -9, "FAIL hung past 60 s\n"
    fails = [l for l in out.splitlines() if l.startswith("FAIL")]
    what = fails[0][:90] if fails else ("-- NOT CAUGHT --" if rc == 0 else "(no FAIL line: crashed or stopped - red)")
    print("%-52s rc=%d %2d FAIL  %s" % (name, rc, len(fails), what))
    if rc == 0:
        missed.append(name)
    shutil.rmtree(d)
print("not caught: %d of %d: %s; bad patterns: %s" % (len(missed), len(MUT), missed, bad))
