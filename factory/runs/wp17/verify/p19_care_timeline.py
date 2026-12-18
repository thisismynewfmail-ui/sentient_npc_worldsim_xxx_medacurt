"""Probe 19: the suite's dark hive (nothing generating) - how long the wards' women stay held after the care reserve
runs out, at 20 s, 120 s and 300 s steps, sampled every 1.2 gh up to 24 gh.  Run from the worktree root."""
import math
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
import hollowstand as HS                    # noqa: E402
from sentient.hollow import economy as ECO  # noqa: E402

GH = T.GH
T.register()
try:
    for dt in (20.0, 120.0, 300.0):
        H2, hv, ids2 = T.small_hive(n=18, kinds=("cradle", "berth", "frame"))
        hv["eco"]["power"]["bank"] = [0.12, 0.12, 0.12]
        hv["lumen"] = int(math.ceil(ECO.care_reserve(hv))) + 1
        hv["eco"]["power"]["lumen_f"] = 0.0
        row, t = [], 0.0
        with T.Frozen():
            while t < 24 * GH - 1e-9:
                HS.run(H2, hv, 60.0, dt=dt) if dt <= 60.0 else HS.run(H2, hv, dt, dt=dt)
                t += 60.0 if dt <= 60.0 else dt
                care = [d for d in hv["devices"].values() if d["kind"] in ("cradle", "berth")]
                kept = sum(1 for d in care for o in d["occ"] if o)
                row.append((round(t / GH, 1), kept, round(ECO.lumen_total(hv), 2), "".join(b[0] for b in hv["eco"]["power"]["band"])))
        first_out = next((r for r in row if r[1] == 0), None)
        print("steps of %4.0f s: cells out at %s gh; wards empty at %s; samples %s"
              % (dt, next((r[0] for r in row if r[2] <= 0.0), None), first_out and first_out[0],
                 [r for r in row][::max(1, len(row) // 12)]))
finally:
    T.forget()
