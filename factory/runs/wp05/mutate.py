import os, shutil, subprocess, sys
SRC = sys.argv[1]; M = sys.argv[2]
MUT = {
 "M1 lumen loot ignores the reserve": ("free = lumen_total(hive) - care_reserve(hive)", "free = lumen_total(hive)"),
 "M2 discharge ignores the reserve": ("free = max(0.0, cells - dis_c * h / CELL_E - reserve)", "free = max(0.0, cells - dis_c * h / CELL_E)"),
 "M3 lumen rationing ignores the reserve": ("            left = max(0.0, left - reserve)", "            left = left"),
 "M4 a dark deck lets its care kinds go": ("    _release_deck(H, hive, d, care_too=False)", "    _release_deck(H, hive, d, care_too=True)"),
 "M5 no dark moves": ("    pw = hive[\"eco\"][\"power\"]\n    dark = [d for d", "    return 0\n    pw = hive[\"eco\"][\"power\"]\n    dark = [d for d"),
 "M6 care_critical ignores the water tag": ("L[\"water\"] < 0.25 and not tagged(hive, \"line:water\", now)", "L[\"water\"] < 0.25"),
 "M7 sabotage writes no tags": ("        if v2:\n            tag(hive, what, h, by, dev.get(\"id\"), key, now)\n            tags.append(what)", "        pass"),
 "M8 sabotage raises an alarm": ("    if key in (\"-\", \"(step)\"):\n        return {\"ok\": True, \"why\": None, \"eff\": key, \"tags\": []}",
                                 "    if key in (\"-\", \"(step)\"):\n        return {\"ok\": True, \"why\": None, \"eff\": key, \"tags\": []}\n    from . import alien_mind as _AM\n    _AM.on_alarm(H, hive, \"sabotage\", None, by=by)"),
 "M9 care is rate-capped like the rest": ("        dis_c = min(care_lack, cells * CELL_E / h)", "        dis_c = min(care_lack, DIS_BASE, cells * CELL_E / h)"),
}
src = open(os.path.join(SRC, "sentient/hollow/economy.py")).read()
for name, (a, b) in MUT.items():
    d = os.path.join(M, name.split()[0])
    if os.path.exists(d): shutil.rmtree(d)
    shutil.copytree(SRC, d, ignore=shutil.ignore_patterns(".git", "web", "userdata", "docs", "__pycache__", "*.pyc"))
    assert src.count(a) == 1, (name, src.count(a))
    open(os.path.join(d, "sentient/hollow/economy.py"), "w").write(src.replace(a, b))
    r = subprocess.run([sys.executable, "-B", "tests/test_hollow_economy.py"], cwd=d, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=300)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    print("%-45s rc=%d  %d FAIL  %s" % (name, r.returncode, len(fails), (fails[0][:110] if fails else "-- NOT CAUGHT --")))
    shutil.rmtree(d)
