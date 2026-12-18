"""Probe: the cost of a settle and the readers on a large hive (240 devices, ~110 held)."""
import os, sys, time
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
import test_hollow_economy as T
from sentient.hollow import economy as ECO
T.register_standins()
try:
    H = HS.stand_h()
    hive = HS.v2_hive(H)          # the fixture's v1 devices (~70)
    kinds = [("sx_stair", 3), ("sx_galley", 3), ("sx_lung", 1), ("sx_yoke", 3), ("sx_orrery", 2), ("sx_orchard", 2),
             ("sx_salter", 2), ("sx_heart", 2), ("sx_fever", 2), ("sx_ward", 1), ("sx_spark", 1), ("sx_relay", 2),
             ("sx_censer", 1), ("galvanic", 3)]
    i = 0
    while len(hive["devices"]) < 240:
        k, d = kinds[i % len(kinds)]
        HS.device(H, hive, k, deck=d, i=500 + i)
        i += 1
    HS.fill(H, hive, 110, seed=9, kinds=("berth", "cradle", "frame", "loom", "sx_ward", "sx_orchard", "sx_stair",
                                          "sx_galley", "sx_lung", "sx_orrery", "galvanic", "sx_yoke", "dynamo"))
    held = sum(1 for dv in hive["devices"].values() for o in dv["occ"] if o)
    def tm(fn, *a, n=20):
        t0 = time.perf_counter()
        for _ in range(n):
            fn(*a)
        return (time.perf_counter() - t0) / n * 1000
    print("devices %d, held %d" % (len(hive["devices"]), held))
    for dt in (1.0, 20.0, 1200.0):
        def st():
            H.s.clock.t += dt
            ECO.settle(H, hive, dt, H.now())
        print("settle dtc=%5.0f: %.2f ms" % (dt, tm(st)))
    print("needs: %.2f ms" % tm(ECO.needs, H, hive))
    print("view: %.2f ms" % tm(ECO.view, hive))
    print("levels_msg: %.2f ms" % tm(ECO.levels_msg, hive))
    print("care_reserve: %.2f ms" % tm(ECO.care_reserve, hive))
    print("care_critical: %.2f ms" % tm(ECO.care_critical, hive))
    print("dark_moves (none dark): %.2f ms" % tm(ECO.dark_moves, H, hive, H.now()))
    from sentient.hollow import beat2
    def b():
        H.s.clock.t += 1.0
        beat2.run(H, hive, 1.0, H.now())
    print("beat2.run near-beat (1 s): %.2f ms" % tm(b, n=10))
finally:
    T.forget_standins()
