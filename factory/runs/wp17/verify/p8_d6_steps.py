"""Probe 8: D6's three game days at the remote tier - one-day steps (the suite) against 120 s and 20 s steps from the
same start: who is still held, who was set down, the bodies, the power.  Is a one-day step the same hive as the
remote cadence (the rules the same, the outcome the same)?  Run from the worktree root."""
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


def run(H0, dt, ids, days=3):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    with T.Frozen():
        HS.run(H, hive, days * DAY, dt=dt)
    BG.flush(H, hive, H.now())
    held = sorted(nid for nid in ids if T.where(H, nid))
    loose = sorted(nid for nid in ids if (H.s.npcs.index[nid].get("taken") or {}).get("stage") == "loose")
    S = T.snap(H, hive, ids)
    pw = hive["eco"]["power"]
    return held, loose, S, (list(pw["bank"]), list(pw["band"]), ECO.lumen_total(hive)), \
        {nid: T.where(H, nid) for nid in ids}


T.register()
try:
    kinds = ("frame", "loom", "cocoon", "organ", "memory", "echo", "dynamo", "cradle", "berth", "bx_press")
    H0, hive0, ids = T.small_hive(n=30, kinds=kinds)
    R = {dt: run(H0, dt, ids) for dt in (DAY, 120.0, 20.0)}
    for dt in (DAY, 120.0, 20.0):
        held, loose, S, pw, wh = R[dt]
        print("steps of %6.0f s: held %2d, set down %2d, power %s" % (dt, len(held), len(loose), pw))
    for dt in (DAY, 120.0):
        ws = T.worst(R[20.0][2], R[dt][2], rel=0.01, abs_={"bank": 0.05, "line": 0.05, "med": 0.03, "lumen": 1.0})
        diff = [nid for nid in ids if R[20.0][4][nid] != R[dt][4][nid]]
        print("20 s vs %6.0f s: %d women in other places; worst: %s" % (dt, len(diff), "; ".join(
            "%s %.4g vs %.4g (score %.1f)" % (k, a, b, s) for c, k, a, b, s in ws[:5])))
finally:
    T.forget()
