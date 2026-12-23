"""WP-15's mutations: each one removes or bends one guard of sentient/hollow/logistics.py in a scratch copy of the tree;
tests/test_hollow_logistics.py must go red for every one.
    PYTHONDONTWRITEBYTECODE=1 python3 -B mutate.py <worktree> <scratch dir>"""
import os, shutil, subprocess, sys
SRC = sys.argv[1]; M = sys.argv[2]
MUT = {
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
 "M17 pneuma worn down with no Lung built": ("                    if lung and ECO.draw_line(hive, \"pneuma\", CRATE_PNEUMA) < CRATE_PNEUMA - 1e-9:",
                                             "                    if ECO.draw_line(hive, \"pneuma\", CRATE_PNEUMA) < CRATE_PNEUMA - 1e-9:"),
 "M19 no cap on a beat's crates": ("ECO.level(hive, \"pneuma\") >= PNEUMA_RUN and sent < CRATES_BEAT:",
                                   "ECO.level(hive, \"pneuma\") >= PNEUMA_RUN:"),
 "M7 every gullet is home at once": ("    if d == 0:\n        arrive(hive, b, \"goods\")\n        return",
                                     "    if True:\n        arrive(hive, b, \"goods\")\n        return"),
 "M8 the loot alarm past the one door": ("            ok = AL.raise_alarm(self.H, hive, \"loot\", LOOT_LEVEL, by, pos=(cell[0] + 0.5, cell[1] + 0.5, cell[2] + 0.5))",
                                         "            hive[\"alarm\"] = hive.get(\"alarm\", 0.0) + LOOT_LEVEL\n            ok = True"),
 "M9 the hoard forgets identity": ("isinstance(s, dict) and isinstance(s.get(\"k\"), str) and same_kind(s, it)",
                                   "isinstance(s, dict) and s.get(\"k\") == it[\"k\"]"),
 "M10 a v1 hive's store takes the v2 path": ("        if is_v2(hive):\n            hoard_add(hive, left, \"store\")\n            return",
                                             "        if True:\n            hoard_add(hive, left, \"store\")\n            return"),
 "M18 a v2 store banks at once": ("        if is_v2(hive):\n            hoard_add(hive, left, \"store\")\n            return",
                                  "        if is_v2(hive):\n            _receive(hive, left, \"store\")\n            return"),
 "M11 unseen hauling while the player watches": ("            if watched:\n                continue                            # (the Drones' haul",
                                                 "            if False:\n                continue                            # (the Drones' haul"),
 "M12 trays never empty out of sight": ("            if not runs and (watched or now - since < TRAY_H_KIND.get(dev.get(\"kind\"), TRAY_H) * GAME_HOUR):",
                                        "            if not runs:"),
 "M13 the open chest written": ("            if cell == opened:\n                continue", "            if False:\n                continue"),
 "M14 a broken vault spills nothing": ("                if lg[\"shown\"][i]:\n                    missing += self._book(hive, i, (x, y, z), {}, lg[\"shown\"][i])",
                                       "                if False:\n                    missing += self._book(hive, i, (x, y, z), {}, lg[\"shown\"][i])"),
 "M15 the router keeps no identity": ("        for f in (\"owner\", \"from\"):\n            if f in part:\n                rec[f] = part[f]",
                                      "        pass"),
 "M16 fluids ride trays": ("RIDES = tuple(r for r in K.STOCKS if r not in COUNTERS and r not in FLUIDS)",
                           "RIDES = tuple(r for r in K.STOCKS if r not in COUNTERS)"),
}
src = open(os.path.join(SRC, "sentient/hollow/logistics.py")).read()
bad = 0
for name, (a, b) in MUT.items():
    d = os.path.join(M, name.split()[0])
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(SRC, d, ignore=shutil.ignore_patterns(".git", "web", "userdata", "docs", "__pycache__", "*.pyc", "node_modules"))
    if src.count(a) != 1:
        print("%-48s -- PATTERN %d TIMES --" % (name, src.count(a)))
        bad += 1
        shutil.rmtree(d)
        continue
    open(os.path.join(d, "sentient/hollow/logistics.py"), "w").write(src.replace(a, b))
    r = subprocess.run([sys.executable, "-B", "tests/test_hollow_logistics.py"], cwd=d, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=300)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    caught = r.returncode != 0
    bad += 0 if caught else 1
    print("%-48s rc=%d  %d FAIL  %s" % (name, r.returncode, len(fails), (fails[0][:100] if fails else "-- NOT CAUGHT --")))
    shutil.rmtree(d)
print("mutations not caught: %d of %d" % (bad, len(MUT)))
