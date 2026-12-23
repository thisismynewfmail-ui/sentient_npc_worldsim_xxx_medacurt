"""Probe F1(1): does a power sabotage tag every deck it starves, and does a deck's tag last until the deck is lit again?"""
import os, sys
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
import test_hollow_economy as T
from sentient.hollow import economy as ECO, kindspec as KS
GH = ECO.GAME_HOUR
T.register_standins()
HS.standin_kind("sx_heavya", slots=2, deck=(1,), shed=4, draw=0.15)
HS.standin_kind("sx_heavyb", slots=2, deck=(2,), shed=4, draw=0.15)
try:
    # A. the generator on the engine deck stopped by the player: the trunk feeds every deck - which decks are tagged?
    H, hive, d = T.hive_with([("sx_gen", 3, 0), ("berth", 1, 2), ("sx_heavya", 1, 2), ("sx_heavyb", 2, 2),
                              ("cradle", 2, 1)], lumen=0)
    gen = d[0]
    KS.SPECS["sx_gen"]["makes"]["power"] = 1.0; ECO._ROWS.clear()
    for _ in range(3):
        H.s.clock.t += 10; ECO.settle(H, hive, 10, H.now())
    pw = hive["eco"]["power"]
    print("before: banks", [round(b, 3) for b in pw["bank"]], pw["band"])
    r = ECO.sabotage(H, hive, gen, "stop", "p", H.now())
    print("A. the generator (deck 3) stopped by the player: tags", r["tags"])
    first = {}
    for i in range(40):
        H.s.clock.t += GH / 2; ECO.settle(H, hive, GH / 2, H.now())
        cc = ECO.care_critical(hive)
        for k in cc:
            first.setdefault(k, ((i + 1) * 0.5, list(pw["band"])))
    print("   banks", [round(b, 3) for b in pw["bank"]], "bands", pw["band"], "failed", pw["failed"])
    print("   care-critical while the player's stop stands (first seen at gh, bands then):", first)
    print("   tags now:", sorted(hive["eco"]["sab"]), "  the generator running:", ECO.running(gen))
    bad = [k for k in first if k in ("deck:1", "deck:2")]
    print("   FINDING A: decks the player's stop starved are care-critical, untagged: %s" % bad if bad else "   ok A")
    # B. the deck tag after the restart, deck 3 still dark
    ECO.resume(gen)
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.06; ECO._ROWS.clear()     # (a weak wheel: deck 3's climb is slow)
    seen = None
    for i in range(80):
        H.s.clock.t += GH / 2; ECO.settle(H, hive, GH / 2, H.now())
        cc = ECO.care_critical(hive)
        if seen is None and any(pw["failed"][x] and ("deck:%d" % (x + 1)) in cc for x in range(3)):
            seen = ((i + 1) * 0.5, list(pw["failed"]), sorted(cc))
    print("B. after the restart (the effect's deck still dark): first untagged care-critical dark deck:", seen)
finally:
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.4; ECO._ROWS.clear()
    T.forget_standins(); HS.forget_kind("sx_heavya"); HS.forget_kind("sx_heavyb")
