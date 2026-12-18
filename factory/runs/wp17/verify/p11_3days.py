"""Probe 11: the design's B-EQ horizon (3 game days, economy_minds.md 9.5/11) on D6's hive with the Cantor held off -
near (1 s, sliced), far (20 s), remote (120 s), with the background as built and with WP-05's stub cursor: who is held
where at the end, the power, the worst stock/line differences against near.  Run from the worktree root."""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
import hollowstand as HS                    # noqa: E402
from sentient.hollow import background as BG  # noqa: E402
from sentient.hollow import economy as ECO  # noqa: E402

DAY = T.DAY


def run(H0, dt, ids, stub=False, days=3):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    with T.Frozen():
        if stub:
            with T.Stub():
                HS.run(H, hive, days * DAY, dt=dt)
        else:
            HS.run(H, hive, days * DAY, dt=dt)
    BG.flush(H, hive, H.now())
    places = {nid: T.where(H, nid) for nid in ids}
    pw = hive["eco"]["power"]
    return places, T.snap(H, hive, ids), (list(pw["band"]), round(ECO.lumen_total(hive), 2))


T.register()
try:
    kinds = ("frame", "loom", "cocoon", "organ", "memory", "echo", "dynamo", "cradle", "berth", "bx_press")
    H0, hive0, ids = T.small_hive(n=30, kinds=kinds)
    for stub in (False, True):
        R = {dt: run(H0, dt, ids, stub=stub) for dt in (1.0, 20.0, 120.0)}
        name = "stub" if stub else "background"
        for dt in (1.0, 20.0, 120.0):
            places, S, pw = R[dt]
            held = sum(1 for v in places.values() if v)
            diff = sum(1 for nid in ids if places[nid] != R[1.0][0][nid])
            ws = T.worst(R[1.0][1], S, rel=0.01, abs_={"bank": 0.05, "line": 0.05, "med": 0.03, "lumen": 1.0},
                         cats=("stock", "line", "bank", "lumen"))
            print("%-10s %5.0f s: held %2d, %2d women not where near has them, bands %s cells %s; worst vs near: %s"
                  % (name, dt, held, diff, pw[0], pw[1],
                     "; ".join("%s %.3g vs %.3g" % (k, a, b) for c, k, a, b, s in ws[:3])))
finally:
    T.forget()
