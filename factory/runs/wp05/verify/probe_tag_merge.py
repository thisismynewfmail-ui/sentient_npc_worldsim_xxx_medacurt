"""Probe F1(1): two effects tag the same thing - does the first effect's window survive the second's?"""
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
    H, hive, d = T.hive_with([("sx_gen", 3, 0), ("dynamo", 3, 2), ("loom", 3, 1)])
    dyn, loom = d[1], d[2]
    now = H.now()
    ECO.sabotage(H, hive, dyn, "jam", "p", now)               # until a Wright's unjam
    t1 = dict(ECO.tagged(hive, "deck:3"))
    ECO.sabotage(H, hive, loom, "lockout:0.2", "p", now)       # a short lockout on the same deck
    t2 = dict(ECO.tagged(hive, "deck:3"))
    for i in range(6):
        H.s.clock.t += GH / 2; ECO.settle(H, hive, GH / 2, H.now())
    print("after the jam:     ", {k: t1[k] for k in ("dev", "eff", "until")})
    print("after the lockout: ", {k: t2[k] for k in ("dev", "eff", "until")})
    print("3 gh later, the dynamo still jammed (running=%s): deck:3 tagged = %s; heat tagged = %s" % (
        ECO.running(dyn), ECO.tagged(hive, "deck:3"), bool(ECO.tagged(hive, "line:heat"))))
finally:
    T.forget_standins()
