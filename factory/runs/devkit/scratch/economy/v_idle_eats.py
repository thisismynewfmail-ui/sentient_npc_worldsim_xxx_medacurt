"""A kind WITHOUT an eco_units hook: what does the engine take for it while it makes nothing (its threshold line is down), and
does it count on a woman past the row's own `stops`?  (economy._demand, economy.workers)"""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
TE.register_standins(); R.install()
HS.standin_kind("sx_plain", slots=2, holds=True, deck=(2,), makes={"silk": 0.5, "pneuma": 0.02}, eats={"salt": 0.1, "water": 0.2, "torque": 0.3},
                stores={"silk": 40.0}, st={}, verbs={"free": "release"}, session={"kind": "session", "cap_h": 200.0},
                med={"strain": {"in": 0.0, "cap": 0.6}}, stops=[[["med.strain", ">=", 0.6]]], live=False)
ECO._ROWS.clear(); R.A._PLANS.clear()
def run(what, stair=True, strain=0.0, halt=False, n=2):
    H, hive, dev = TE.hive_with(list(R.AROUND) + [("sx_plain", 2, n)], seed=4)
    d = [x for x in hive["devices"].values() if x["kind"] == "sx_plain"][0]
    hive["eco"]["stock"]["salt"] = 9.0
    for nid in d["occ"]:
        if nid: H.s.npcs.index[nid]["med"]["strain"] = strain
    if halt: ECO.sabotage(H, hive, d, "stop", "p", H.now())
    if not stair:
        for x in hive["devices"].values():
            if x["kind"] == "sx_stair": ECO.sabotage(H, hive, x, "stop", "p", H.now())
    R.go(H, hive, 2.0)
    s0, w0 = R.used(hive, "salt"), R.used(hive, "water")
    R.go(H, hive, 4.0)
    print("  %-46s torque %.2f: salt %.3f, water %.3f a gh; economy.made reads silk %.3f, pneuma %.3f" % (what, ECO.level(hive, "torque", d), (R.used(hive, "salt") - s0) / 4,
          (R.used(hive, "water") - w0) / 4, ECO.made(H, hive, d, "silk", 1.0), ECO.made(H, hive, d, "pneuma", 1.0)))
print("two women in it; the row: silk 0.5, pneuma 0.02, salt 0.1, water 0.2 a place, torque from 0.3")
run("nobody in it (the drinking water of the hive)", n=0)
run("it works")
run("the stair stopped: it stands", stair=False)
run("both at the row's `stops`", strain=0.6)
run("stopped by a verb", halt=True)
