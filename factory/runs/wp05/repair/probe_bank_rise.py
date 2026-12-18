"""Repair probe: why do decks 1 and 2 climb while nothing generates (the generator stopped, no cells)?"""
import os, sys
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
import test_hollow_economy as T
from sentient.hollow import economy as ECO, kindspec as KS
GH = ECO.GAME_HOUR
T.register_standins()
HS.standin_kind("sx_heavy", slots=2, deck=(1,), shed=4, draw=0.15)
try:
    H, hive, d = T.hive_with([("sx_gen", 3, 0), ("berth", 1, 2), ("sx_heavy", 1, 2), ("sx_heavy", 2, 2),
                              ("cradle", 2, 1)], lumen=0)
    gen = d[0]
    pw = hive["eco"]["power"]
    ECO.sabotage(H, hive, gen, "stop", "p", H.now())
    for i in range(60):
        H.s.clock.t += GH / 2; r = ECO.settle(H, hive, GH / 2, H.now())
        if i >= 36 and i < 46:
            print("%.1f gh banks %s need %s care %s gen %s supply %s dis %s lumen %.3f occ %s" % ((i+1)*0.5,
                  [round(b, 4) for b in pw["bank"]], pw["need"], pw["care"], pw["gen"], pw.get("supply"), pw.get("dis"),
                  ECO.lumen_total(hive), [sum(1 for o in dv["occ"] if o) for dv in d.values()]))
finally:
    T.forget_standins(); HS.forget_kind("sx_heavy")
