"""Verifier probe (WP-15): can a vault take reach under the lumen care reserve (audit D3)?
Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this> """
import math, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_logistics as T
import hollowstand as HS
from sentient.hollow import economy as ECO
from sentient.hollow import logistics as L

def lumen_chest(H, hive):
    v = [tuple(c) for c in hive["a"]["vaults"]]
    return v[1]

def scenario(open_chest, drain):
    H, hive = T.rig()
    eco = hive["eco"]
    HS.fill(H, hive, 6, kinds=("berth", "cradle"))
    res = ECO.care_reserve(hive)
    hive["lumen"], eco["power"]["lumen_f"] = int(math.floor(res)) + 3, 0.7
    T.hall(H, hive)
    H.logi.mirror(hive)
    c = lumen_chest(H, hive)
    t = T.tile_of(H, c)
    shown = T.inv_count(t, "lumen_cell")
    if open_chest:
        H.s.player.open = {"kind": "container", "pos": list(c)}
    # care draws on the battery (a FAILED deck's warmth runs from the reserve): the stock falls under the reserve
    ECO.draw(hive, "lumen", drain, care=True)
    if not open_chest:
        pass   # (no pass between the care draw and the take: the 5-second window)
    before = ECO.lumen_total(hive)
    # the player takes every cell the chest still shows
    for i, s in enumerate(t["inv"]):
        if s and s["k"] == "lumen_cell":
            t["inv"][i] = None
    with T.Alarms():
        H.logi.mirror(hive)
    after = ECO.lumen_total(hive)
    print("open=%s drain=%.1f reserve=%.2f shown=%d  battery before take %.2f -> after %.2f  (taken from the reserve: %.2f)"
          % (open_chest, drain, res, shown, before, after, max(0.0, min(before, res) - after)))
    return res, before, after

if __name__ == "__main__":
    r1 = scenario(True, 4.0)
    r2 = scenario(False, 1.0)
    r3 = scenario(True, 0.0)
