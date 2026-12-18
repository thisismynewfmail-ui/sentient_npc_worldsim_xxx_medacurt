"""Repair probe: a power maker stopped by the player - which decks are tagged, for how long, and is any starved deck
ever care-critical while the player's effect stands (F1(1))?"""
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
    for _ in range(3):
        H.s.clock.t += 10; ECO.settle(H, hive, 10, H.now())
    r = ECO.sabotage(H, hive, gen, "stop", "p", H.now())
    print("tags", r["tags"], "bands at the stop", pw["band"])
    print("deck:1 entry", ECO.tagged(hive, "deck:1")["of"])
    bad = []
    for i in range(60):
        H.s.clock.t += GH / 2; ECO.settle(H, hive, GH / 2, H.now())
        cc = ECO.care_critical(hive)
        if any(k.startswith("deck:") for k in cc):
            bad.append(((i + 1) * 0.5, sorted(cc), list(pw["band"])))
        if i % 10 == 9:
            print("  %.1f gh stopped: banks %s bands %s tagged %s" % ((i + 1) * 0.5, [round(b, 3) for b in pw["bank"]],
                  pw["band"], [w for w in ("deck:1", "deck:2", "deck:3") if ECO.tagged(hive, w)]))
    print("care-critical decks while stopped:", bad[:3])
    ECO.resume(gen, hive=hive)
    bad = []
    for i in range(120):
        H.s.clock.t += GH / 2; ECO.settle(H, hive, GH / 2, H.now())
        cc = ECO.care_critical(hive)
        tg = [w for w in ("deck:1", "deck:2", "deck:3") if ECO.tagged(hive, w)]
        if any(k.startswith("deck:") for k in cc):
            bad.append(((i + 1) * 0.5, sorted(cc), list(pw["band"])))
        if i % 10 == 9:
            print("  %.1f gh after restart: banks %s bands %s failed %s tagged %s" % ((i + 1) * 0.5,
                  [round(b, 3) for b in pw["bank"]], pw["band"], pw["failed"], tg))
    print("care-critical decks after the restart:", bad[:3])
finally:
    T.forget_standins(); HS.forget_kind("sx_heavy")
