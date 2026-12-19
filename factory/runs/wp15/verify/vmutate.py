"""Verifier's extra mutations (WP-15): guards the builder's 19 do not touch. Each bends one line of
sentient/hollow/logistics.py in a scratch copy; tests/test_hollow_logistics.py should go red.
    PYTHONDONTWRITEBYTECODE=1 python3 -B vmutate.py <worktree> <scratch dir>"""
import os, shutil, subprocess, sys
SRC = sys.argv[1]; M = sys.argv[2]
MUT = {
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
     "if _st(hive).get(\"dirty\") and self._near_hall(hive):", "if False:"),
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
}
src = open(os.path.join(SRC, "sentient/hollow/logistics.py")).read()
missed = []
for name, (a, b) in MUT.items():
    d = os.path.join(M, name.split()[0])
    if os.path.exists(d):
        shutil.rmtree(d)
    if src.count(a) != 1:
        print("%-52s -- PATTERN %d TIMES --" % (name, src.count(a)))
        continue
    shutil.copytree(SRC, d, ignore=shutil.ignore_patterns(".git", "web", "userdata", "docs", "__pycache__", "*.pyc",
                                                          "node_modules"))
    open(os.path.join(d, "sentient/hollow/logistics.py"), "w").write(src.replace(a, b))
    r = subprocess.run([sys.executable, "-B", "tests/test_hollow_logistics.py"], cwd=d, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=300)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    print("%-52s rc=%d %2d FAIL  %s" % (name, r.returncode, len(fails), (fails[0][:90] if fails else "-- NOT CAUGHT --")))
    if r.returncode == 0:
        missed.append(name)
    shutil.rmtree(d)
print("not caught: %d of %d: %s" % (len(missed), len(MUT), missed))
