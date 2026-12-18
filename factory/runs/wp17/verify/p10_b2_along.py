"""Probe 10: B2 (the plan's acceptance: the cursor's slices = every device every beat within 1 % over a game day)
sampled along the day - B2's hive at 1 s beats, sliced and with WP-05's stub, compared every 120 clock s (every device
flushed to the sample time on a copy).  And B2 over 3 game days at the end.  Run from the worktree root."""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
import hollowstand as HS                    # noqa: E402
from sentient.hollow import background as BG  # noqa: E402

DAY, GH = T.DAY, T.GH


def run(H0, ids, stub, days=1.0, every=120.0):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    snaps = []
    with T.Frozen():
        for i in range(int(round(days * DAY / every))):
            if stub:
                with T.Stub():
                    HS.run(H, hive, every, dt=1.0)
            else:
                HS.run(H, hive, every, dt=1.0)
            if every >= days * DAY:
                BG.flush(H, hive, H.now())
                snaps.append(T.snap(H, hive, ids))
                continue
            Hc = HS.clone(H)
            BG.flush(Hc, Hc.hives["h1"], Hc.now())
            snaps.append(T.snap(Hc, Hc.hives["h1"], ids))
    return snaps


T.register()
try:
    kinds = ("bx_press", "frame", "cocoon", "organ", "memory", "echo", "cradle", "berth")
    H0, hive0, ids = T.small_hive(n=26, kinds=kinds)
    A, B = run(H0, ids, False), run(H0, ids, True)
    w = {}
    for h in range(len(A)):
        for c, k, a, b, s in T.worst(A[h], B[h], rel=0.01):
            if c not in w or s > w[c][4]:
                w[c] = ((h + 1) * 120.0 / GH, k, a, b, s)
    print("B2 along the day (score <= 1 passes):")
    for c, v in sorted(w.items(), key=lambda e: -e[1][4]):
        print("   %-6s %6.2f at %5.1f gh: %s %.4g vs %.4g" % (c, v[4], v[0], v[1], v[2], v[3]))
    A3, B3 = run(H0, ids, False, days=3.0, every=3 * DAY), run(H0, ids, True, days=3.0, every=3 * DAY)
    ws = T.worst(A3[-1], B3[-1], rel=0.01)
    print("B2 after 3 game days: %s" % "; ".join("%s %.4g vs %.4g (%.2f)" % (k, a, b, s) for c, k, a, b, s in ws[:5]))
finally:
    T.forget()
