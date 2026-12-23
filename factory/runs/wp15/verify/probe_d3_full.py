"""Verifier probe (WP-15): the worst case of the stale lumen offer - a full stack (32) shown, the chest held open while a
dark deck's care draws the battery just under the reserve, then every shown cell taken.
Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this>"""
import math, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_logistics as T
import hollowstand as HS
from sentient.hollow import economy as ECO

H, hive = T.rig()
eco = hive["eco"]
HS.fill(H, hive, 6, kinds=("berth", "cradle"))
res = ECO.care_reserve(hive)
hive["lumen"], eco["power"]["lumen_f"] = int(math.floor(res)) + 40, 0.0
T.hall(H, hive); H.logi.mirror(hive)
c = [tuple(v) for v in hive["a"]["vaults"]][1]
t = T.tile_of(H, c)
shown = T.inv_count(t, "lumen_cell")
H.s.player.open = {"kind": "container", "pos": list(c)}
need = ECO.lumen_total(hive) - (res - 0.5)
ECO.draw(hive, "lumen", need, care=True)        # a dark deck's care runs the battery down to just under the reserve
before = ECO.lumen_total(hive)
for i, s in enumerate(t["inv"]):
    if s and s["k"] == "lumen_cell":
        t["inv"][i] = None
with T.Alarms():
    H.logi.mirror(hive)
print("reserve %.2f cells; chest showed %d; battery when taken %.2f -> after the take %.2f; debt %s"
      % (res, shown, before, ECO.lumen_total(hive), eco["debt"].get("lumen")))
