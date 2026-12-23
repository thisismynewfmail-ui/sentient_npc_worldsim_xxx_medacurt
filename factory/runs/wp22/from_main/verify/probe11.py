"""WP-22 verifier probe 11: F1(6)'s combat link through the stock - six wounded units mending (cantor.mend, as
HollowRest will call it) for 4 game hours: does the ichor need (and so the Bellows' want) rise?  Run from the worktree
root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this file>"""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_cantor2 as T            # noqa: E402
from sentient.hollow import alloc as A     # noqa: E402
from sentient.hollow import cantor as C    # noqa: E402
from sentient.hollow import economy as ECO     # noqa: E402

GH = T.GH
HS, H, hive, ids = T._world(4, kinds=("berth", "cradle"))
T.live_kind("sx_ichor", slots=1, holds=True, capacity=True, deck=(2,), makes={"ichor": 35.0},
            session={"kind": "session", "cap_h": 8.0}, body=dict(T.HEART_ROW["body"]))
try:
    HS.device(H, hive, "sx_ichor", deck=2)
    hive["eco"]["line"]["heat"] = [1.0, 1.0, 1.0]
    occ = ECO.occupancy(H, hive)
    tgt = ECO._targets(hive, occ).get("ichor")
    hive["eco"]["stock"]["ichor"] = float(tgt)            # (the hive at its ichor target: no need)
    n0 = C.needs_of(H, hive, H.now()).get("ichor")
    units = []
    for i in range(6):
        u = T._unit(H, hive, "uW%d" % i, "sentinel", world=True)
        for p in u.body.parts.values():
            p["hp"] = p["max"] * 0.1
        units.append(H.s.npcs.index["uW%d" % i])
    rates = [C.mend(H, hive, u, 4 * GH) for u in units]    # (each mends 4 game hours at a rest niche)
    s1 = ECO.stock_of(hive, "ichor")
    n1 = C.needs_of(H, hive, H.now()).get("ichor")
    print(("ok   " if (n1 or 0) <= (n0 or 0) + 1e-9 else "BAD  ")
          + "P19 F1(6): the hive at its ichor target (%.1f, need %.3f); six wounded units mend 4 gh each (rates %r): "
            "the stock %.1f, the ichor need %.3f -> %.3f (a combat link: the Bellows' want rises with wounds)"
          % (tgt, n0 or 0, sorted(set(rates)), s1, n0 or 0, n1 or 0))
finally:
    T.forget_live("sx_ichor")
