"""Probe 15: D6's care check at the remote cadence too - a dark hive with nothing generating (the suite's setup), the
wards' women and care's feeding after N = 6 gh and after 12 gh at 20 s, 120 s and 6 gh steps.  Run from the worktree
root."""
import math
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

GH = T.GH

T.register()
try:
    span = ECO.RESERVE_H * GH
    for total in (span - 1.0, 2 * span):
        for dt in (20.0, 120.0, span):
            H2, hv, ids2 = T.small_hive(n=18, kinds=("cradle", "berth", "frame"))
            hv["eco"]["power"]["bank"] = [0.12, 0.12, 0.12]
            hv["lumen"] = int(math.ceil(ECO.care_reserve(hv))) + 1
            hv["eco"]["power"]["lumen_f"] = 0.0
            with T.Frozen():
                HS.run(H2, hv, total, dt=dt)
            BG.flush(H2, hv, H2.now())
            care = [d for d in hv["devices"].values() if d["kind"] in ("cradle", "berth")]
            frames = [d for d in hv["devices"].values() if d["kind"] == "frame"]
            kept = sum(1 for d in care for o in d["occ"] if o)
            fr = sum(1 for d in frames for o in d["occ"] if o)
            sat = min([min((d.get("sat") or {"x": 1.0}).values() or [1.0]) for d in care if any(d["occ"])] or [1.0])
            alive = all(H2.s.npcs.index[nid].get("alive") for nid in ids2)
            print("%5.1f gh at steps of %6.0f s: wards keep %2d, frames hold %d, care fed %.3f, cells %.2f, bands %s, "
                  "all alive %s" % (total / GH, dt, kept, fr, sat, ECO.lumen_total(hv), hv["eco"]["power"]["band"],
                                    alive))
finally:
    T.forget()
