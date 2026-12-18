"""Probe 5: the EQ hive (no moves) over 3 game days at 1 s / 20 s / 120 s beats: lumen cells, the banks, the bands
and the frames' gem progress sampled every 2 game hours - where and why does the remote run drift from the near one?
Run from the worktree root."""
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
GH = T.GH
DAYS = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0


def trace(H0, dt, every=2 * GH):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    rows = []
    t = 0.0
    with T.Frozen():
        while t < DAYS * DAY - 1e-9:
            HS.run(H, hive, every, dt=dt)
            t += every
            pw = hive["eco"]["power"]
            frames = sorted((d for d in hive["devices"].values() if d["kind"] == "frame"), key=lambda d: d["id"])
            prog = sum(float(d.get("out", 0) or 0) + float((d.get("st") or {}).get("gem", 0) or 0) for d in frames)
            held = sum(1 for d in hive["devices"].values() for o in d.get("occ") or () if o)
            rows.append((t / GH, ECO.lumen_total(hive), list(pw["bank"]), list(pw["band"]), prog, held,
                         round(pw.get("gen", 0.0), 4)))
    return rows


T.register()
try:
    H0, hive0, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA)
    R = {dt: trace(H0, dt) for dt in (1.0, 20.0, 120.0)}
    print("gh   | cells 1s / 20s / 120s     | banks 1s              | banks 120s            | bands 1s / 120s | gem prog 1s / 120s | held 1s/120s | gen 1s/120s")
    for i in range(len(R[1.0])):
        a, b, c = R[1.0][i], R[20.0][i], R[120.0][i]
        print("%4.0f | %6.3f %6.3f %6.3f | %s | %s | %s / %s | %6.3f %6.3f | %d %d | %s %s"
              % (a[0], a[1], b[1], c[1], [round(x, 3) for x in a[2]], [round(x, 3) for x in c[2]],
                 "".join(x[0] for x in a[3]), "".join(x[0] for x in c[3]), a[4], c[4], a[5], c[5], a[6], c[6]))
finally:
    T.forget()
