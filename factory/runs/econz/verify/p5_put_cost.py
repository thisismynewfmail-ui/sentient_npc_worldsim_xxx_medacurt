"""Verifier probe p5: plan WP-ECONZ (e) - "put() -> caps() walks every device outside a settle: O(N) a call".  The cost
of one ECO.put / ECO.cap_of / ECO.made call on hives of 30 .. 600 devices, outside any scope (a kind's tick in the
world, a panel's loot, logistics) and inside one (the beat), in microseconds.  Linear in N outside a scope = still
O(N) a call.

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p5_put_cost.py <worktree>
"""
import copy
import os
import sys
import time

WT = sys.argv[1]
sys.path.insert(0, WT)
sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as TB                       # noqa: E402
import hollowstand as HS                                    # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402

TB.register()
full = TB.large_plan(copies=3)


def hive_of(n):
    H = HS.stand_h()
    plan = copy.deepcopy(full)
    plan["devices"] = [copy.deepcopy(s) for s in full["devices"][:min(n, len(full["devices"]))]]
    hive = HS.v2_hive(H, plan=plan)
    for i in range(max(0, n - len(hive["devices"]))):
        HS.device(H, hive, "bx_press", deck=2, i=2000 + i)
    HS.fill(H, hive, int(0.4 * len(hive["devices"])), seed=9, kinds=HS.FILL_ORDER + ("bx_press",))
    return H, hive


def us(fn, reps=2000):
    t0 = time.perf_counter()
    for _ in range(reps):
        fn()
    return 1e6 * (time.perf_counter() - t0) / reps


scope = getattr(ECO, "scope", None)
for n in (30, 100, 237, 400, 600):
    H, hive = hive_of(n)
    HS.device(H, hive, "bx_press", deck=2, i=1999)
    dev = next(d for d in hive["devices"].values() if d["kind"] == "bx_press")
    ECO.cap_of(hive, "plates")
    out = us(lambda: ECO.put(hive, "plates", 1e-6, dev))
    cap = us(lambda: ECO.cap_of(hive, "plates"))
    mk = us(lambda: ECO.made(H, hive, dev, "plates", 0.01))
    ins = None
    if scope is not None:
        with scope(hive):
            ECO.cap_of(hive, "plates")
            ins = us(lambda: ECO.put(hive, "plates", 1e-6, dev))
    print("devices %3d: outside a scope put %.1f us, cap_of %.1f us, made %.1f us; inside a scope put %s us"
          % (len(hive["devices"]), out, cap, mk, "%.1f" % ins if ins is not None else "-"))
TB.forget()
