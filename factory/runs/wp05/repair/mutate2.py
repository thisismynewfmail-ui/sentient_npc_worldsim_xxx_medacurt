"""The WP-05 repair's mutation check: each rule the package adds (the builder's nine and the repair's), broken in a
scratch copy of the worktree, must turn its suite red.  Usage: python3 -B mutate2.py <worktree> <scratch dir>."""
import os
import shutil
import subprocess
import sys

SRC, M = sys.argv[1], sys.argv[2]
ECO_F = "sentient/hollow/economy.py"
ECO_T = ["tests/test_hollow_economy.py"]
TWIN_T = ["tests/hivetwin.py", "--self-test"]
MUT = [
    # the builder's nine (D3, F1(1), F-5), on the code as it stands now
    ("M1 lumen loot ignores the reserve", ECO_F, "free = lumen_total(hive) - care_reserve(hive)",
     "free = lumen_total(hive)", ECO_T),
    ("M2 discharge ignores the reserve", ECO_F, "free = max(0.0, cells - dis_c * h / CELL_E - reserve)",
     "free = max(0.0, cells - dis_c * h / CELL_E)", ECO_T),
    ("M3 lumen rationing ignores the reserve", ECO_F, "            left = max(0.0, left - reserve)",
     "            left = left", ECO_T),
    ("M4 a dark deck lets its care kinds go", ECO_F, "    _release_deck(H, hive, d, care_too=False)",
     "    _release_deck(H, hive, d, care_too=True)", ECO_T),
    ("M5 no dark moves", ECO_F, "    pw = hive[\"eco\"][\"power\"]\n    dark = [d for d",
     "    return 0\n    pw = hive[\"eco\"][\"power\"]\n    dark = [d for d", ECO_T),
    ("M6 care_critical ignores the water tag", ECO_F, "L[\"water\"] < 0.25 and not tagged(hive, \"line:water\", now)",
     "L[\"water\"] < 0.25", ECO_T),
    ("M7 sabotage writes no tags", ECO_F,
     "            tag(hive, what, h, by, dev.get(\"id\"), key, now, lvl=lvl, band=band)\n",
     "            pass\n", ECO_T),
    ("M8 sabotage raises an alarm", ECO_F,
     "    if key in (\"-\", \"(step)\"):\n        return {\"ok\": True, \"why\": None, \"eff\": key, \"tags\": []}",
     "    if key in (\"-\", \"(step)\"):\n        return {\"ok\": True, \"why\": None, \"eff\": key, \"tags\": []}\n"
     "    from . import alien_mind as _AM\n    _AM.on_alarm(H, hive, \"sabotage\", None, by=by)", ECO_T),
    ("M9 care is rate-capped like the rest", ECO_F, "        dis_c = min(care_lack, cells * CELL_E / h)",
     "        dis_c = min(care_lack, DIS_BASE, cells * CELL_E / h)", ECO_T),
    # the repair's: finding 1 (the twin sees a death)
    ("R1 the twin forgets its roster", "tests/hivetwin.py", "    for nid in ids or ():\n        if nid not in roster:",
     "    for nid in ():\n        if nid not in roster:", TWIN_T),
    ("R2 the twin never reports a death", "tests/hivetwin.py",
     "            if b_alive and o_lost and nid not in lost:", "            if False:", TWIN_T),
    ("R3 a gone woman counts as alive", "tests/hivetwin.py",
     "            o_lost = not o.get(\"alive\", True) or o.get(\"out\") == \"gone\"",
     "            o_lost = not o.get(\"alive\", True)", TWIN_T),
    # finding 2 (power effects tag every deck they starve)
    ("R4 a power effect tags only its own deck", ECO_F,
     "    p = str(key or \"\").split(\":\")\n    makes = (sp or {}).get(\"makes\") or {}\n",
     "    return False\n    p = str(key or \"\").split(\":\")\n    makes = (sp or {}).get(\"makes\") or {}\n", ECO_T),
    ("R5 a starved deck's tag ignores its band", ECO_F,
     "        if 0 <= d < 3 and BAND_RANK.get(eco[\"power\"][\"band\"][d], 0) > BAND_RANK[b0]:",
     "        if False:", ECO_T),
    # finding 3 (a tag keeps every effect behind it)
    ("R6 a later effect replaces the first", ECO_F,
     "    of = _entries(eco[\"sab\"].get(what))\n    e = None", "    of = []\n    e = None", ECO_T),
    ("R7 a stopped device no longer holds its tag", ECO_F,
     "    if dev is not None and e0 in (\"stop\", \"jam\", \"break\") and not running(dev):\n        return True",
     "    pass", ECO_T),
    # finding 4 (a dark deck's women to the wards)
    ("R8 dark moves fill the Hush Cradles first", ECO_F,
     "    out = []\n    if failing:\n        out += list(K.recovery_for(failing if failing in K.VITALS else None, 2))",
     "    out = list(K.recovery_for(None, 2))\n    if failing:\n        pass", ECO_T),
    # finding 5 (only comfort is care)
    ("R9 any heat weight is comfort", ECO_F, "    return sp[\"heat\"] > 0 and sp.get(\"key\") in COMFORT_KINDS",
     "    return sp[\"heat\"] > 0 and \"heat\" not in sp[\"mult\"]", ECO_T),
    # finding 6 (RELEASE by the kind's own shed)
    ("R10 RELEASE keeps the doctrine's kinds", ECO_F, "        s = sp[\"shed\"]\n        if s is None or s > 4",
     "        s = eff_shed(hive, sp)\n        if s is None or s > 4", ECO_T),
    # finding 7 (build_hive2's plan)
    ("R11 plan_for dumps the raw plan", "tools/hollow_economy.py",
     "        return HS.trim_plan(G.build_hive2(seed, doctrine, size, blocks=False)), \"build_hive2\"",
     "        plan = G.build_hive2(seed, doctrine, size, blocks=False)\n        plan.pop(\"grid\", None)\n"
     "        return json.loads(json.dumps(plan, default=lambda o: sorted(o) if isinstance(o, set) else str(o))), "
     "\"build_hive2\"", ECO_T),
    # finding 8 (the clock's hour)
    ("R12 needs() forgets 06:00", ECO_F, "    hour = (_fin(eco.get(\"t\")) / GAME_HOUR + DAY0_H) % 24.0",
     "    hour = (_fin(eco.get(\"t\")) / GAME_HOUR) % 24.0", ECO_T),
    # finding 9 (windows and undo paths)
    ("R13 a water hold empties the reserve", ECO_F, "    return max(_fin(floor, 0.0), WATER_RESERVE) * cap_of(hive, \"water\")",
     "    return _fin(floor, 0.0) * cap_of(hive, \"water\")", ECO_T),
    ("R14 a restart leaves the shift cut", ECO_F, "        if sh.get(\"cut\") and mine:", "        if False:", ECO_T),
    ("R15 a cut vein cuts nothing", ECO_F,
     "                if 0 <= d < 3 and not _off(held_off, dev[\"id\"], \"calm\", d):",
     "                if 0 <= d < 3:", ECO_T),
    ("R16 a bled pawl holds nothing", ECO_F,
     "                st[\"w\"] = round(min(_fin(st.get(\"w\"), 0.0), floor), 6)", "                pass", ECO_T),
    ("R17 a refilled line's tag is a fixed window", ECO_F,
     "        if kind == \"line\" and key in LVL_LINES and _level(hive, key, did) < _fin(lvl) - 1e-6:",
     "        if False:", ECO_T),
    # the --out refusal
    ("R18 --out refused only in the tool's checkout", "tools/hollow_economy.py",
     "        if os.path.exists(os.path.join(p, \".git\")):", "        if False:", ECO_T),
]
ONLY = [x for x in (sys.argv[3].split(",") if len(sys.argv) > 3 else []) if x]
if ONLY:
    MUT = [m for m in MUT if m[0].split()[0] in ONLY]
caught = 0
for name, f, a, b, cmd in MUT:
    d = os.path.join(M, name.split()[0])
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(SRC, d, ignore=shutil.ignore_patterns(".git", "web", "userdata", "docs", "__pycache__", "*.pyc"))
    src = open(os.path.join(SRC, f)).read()
    if src.count(a) != 1:
        print("%-48s BAD MUTATION (the text is there %d times)" % (name, src.count(a)))
        shutil.rmtree(d)
        continue
    open(os.path.join(d, f), "w").write(src.replace(a, b))
    r = subprocess.run([sys.executable, "-B"] + cmd, cwd=d, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=300)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    caught += bool(r.returncode != 0 and fails)
    print("%-48s rc=%d  %d FAIL  %s" % (name, r.returncode, len(fails), (fails[0][:100] if fails else "-- NOT CAUGHT --")))
    shutil.rmtree(d)
print("%d/%d caught" % (caught, len(MUT)))
