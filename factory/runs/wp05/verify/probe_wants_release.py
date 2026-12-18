"""Probe 2.5 RELEASE + the doctrine shift: eff_shed() lifts a WANTS kind of shed 4 to 5, so in RELEASE it is never let
go (the labour lines of a labor hive keep their women working through a brown-out until the deck fails)."""
import os, sys
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
import test_hollow_economy as T
from sentient.hollow import economy as ECO, kindspec as KS
GH = ECO.GAME_HOUR
T.register_standins()
HS.standin_kind("sx_climb", slots=2, deck=(3,), shed=4, draw=0.005, makes={"torque": 0.15},
                mult=("rhythm", "tone", "grip"), doctrine={"wants": {"labor": 1.3}, "gate": None})
try:
    for doc in ("labor", "harvest"):
        H, hive, d = T.hive_with([("sx_gen", 3, 0), ("sx_climb", 3, 2), ("frame", 3, 1)], doctrine=doc, lumen=0)
        KS.SPECS["sx_gen"]["makes"]["power"] = 0.0; ECO._ROWS.clear()
        pw = hive["eco"]["power"]
        pw["bank"][2] = 0.12                       # deck 3 in RELEASE
        out = []
        for i in range(6):
            H.s.clock.t += 1.0; ECO.settle(H, hive, 1.0, H.now())
            out.append((pw["band"][2], sum(1 for o in d[1]["occ"] if o), sum(1 for o in d[2]["occ"] if o)))
        print("%-7s eff_shed(climb)=%s  beats (band, held on the climb, held on the frame): %s" % (
            doc, ECO.eff_shed(hive, ECO.row("sx_climb")), out))
        KS.SPECS["sx_gen"]["makes"]["power"] = 0.4; ECO._ROWS.clear()
finally:
    T.forget_standins(); HS.forget_kind("sx_climb")
