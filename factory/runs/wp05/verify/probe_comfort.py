"""Probe: _comfort() reads any heat weight without 'heat' in mult as a comfort lamp (care).  The Orrery's and the
Bellows' heat (R2: 0.01, 0.005; production kinds, not in 2.6's comfort list) and the Arbour's resin cure (2.6: a growth
consumer) then get care-first power in cold halls and draw on the lumen care reserve, which only care may draw (D3)."""
import os, sys
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
import test_hollow_economy as T
from sentient.hollow import economy as ECO, kindspec as KS
GH = ECO.GAME_HOUR
T.register_standins()
# R2's rows as WP-31 will write them (heat column; mult column)
HS.standin_kind("sx_bellows", slots=1, deck=(2,), shed=3, draw=0.005, makes={"ichor": 35.0}, eats={"water": 0.04},
                heat=0.005, mult=("rhythm", "perfusion", "anatomy"))
try:
    for k in ("sx_orrery", "sx_bellows", "sx_orchard", "sx_ward", "cradle", "cocoon", "vine", "rest"):
        sp = ECO.row(k)
        print("%-11s care=%-5s heat=%-6s mult=%-40s -> _comfort=%s" % (k, sp["care"], sp["heat"], sp["mult"], ECO._comfort(sp)))
    H, hive, d = T.hive_with([("sx_gen", 3, 0), ("sx_orrery", 2, 1), ("sx_bellows", 2, 1), ("berth", 1, 1)], lumen=0)
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.0; ECO._ROWS.clear()      # (no supply: everything is on the cells)
    eco = hive["eco"]; pw = eco["power"]
    eco["line"]["heat"] = [0.2, 0.2, 0.2]
    res = ECO.care_reserve(hive)
    ECO._set_lumen(hive, res)                                          # the cells exactly at the care reserve
    print("care reserve %.3f cells (it counts the orrery's and the bellows' 'lamps': %s)" % (
        res, [round(x, 4) for x in ECO._care_load(hive)]))
    H.s.clock.t += GH
    ECO.settle(H, hive, GH, H.now())
    print("after 1 gh: care per deck %s (deck 2: the orrery 0.01 + the bellows 0.005 counted as care)" % pw["care"])
    print("cells %.3f, the reserve %.3f; spent on care %.3f cells, of which the production kinds' heat %.3f" % (
        ECO.lumen_total(hive), res, res - ECO.lumen_total(hive), (0.01 + 0.005) * 1.0 / ECO.CELL_E))
finally:
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.4; ECO._ROWS.clear()
    T.forget_standins(); HS.forget_kind("sx_bellows")
