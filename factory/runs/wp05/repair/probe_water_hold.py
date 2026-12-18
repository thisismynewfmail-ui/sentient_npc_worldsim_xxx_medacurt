"""Repair probe: a water hold at the drinking reserve - what the cisterns do beat by beat."""
import os, sys
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
import test_hollow_economy as T
from sentient.hollow import economy as ECO
GH = ECO.GAME_HOUR
T.register_standins()
try:
    H, hive, d = T.hive_with([("sx_gen", 3, 0), ("sx_yoke", 3, 2), ("berth", 1, 2), ("sx_lung", 1, 4), ("sx_heart", 2, 1)])
    yoke = d[1]
    eco = hive["eco"]
    for _ in range(8):
        H.s.clock.t += GH / 2; ECO.settle(H, hive, GH / 2, H.now())
    cap = ECO.cap_of(hive, "water")
    eco["water_u"] = 0.8 * cap
    r0 = ECO.sabotage(H, hive, yoke, "line_zero:water:0", "p", H.now())
    print("cap", cap, "after :0", eco["water_u"], "floor", ECO.WATER_RESERVE * cap, r0)
    r1 = ECO.sabotage(H, hive, yoke, "line_zero:water:3", "p", H.now())
    print(r1, eco["hold"])
    for i in range(6):
        H.s.clock.t += GH / 2; ECO.settle(H, hive, GH / 2, H.now())
        print(i, "water_u", eco["water_u"], "line", eco["line"]["water"], "debt", eco["debt"], "cap", ECO.cap_of(hive, "water"))
finally:
    T.forget_standins()
