"""Probe 7: EQ along the day in two windows - the start (up to 7.2 gh) and the rest (7.2 .. 24 gh) - for the background
as built and for WP-05's stub cursor (every device every beat), each tier against its own 1 s run.  Sampled every
120 clock s (a whole number of beats at each tier), the suite's tolerances (score <= 1 passes).  Shows whether the
along-the-day gaps are the background's or the beat's (the settle reads the beat before).  Run from the worktree root."""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
import hollowstand as HS                    # noqa: E402
from sentient.hollow import background as BG  # noqa: E402
from sentient.hollow import beat2           # noqa: E402

DAY, GH = T.DAY, T.GH


def run(H0, dt, script, ids, stub=False):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    t0 = H.now()
    todo = sorted(script)
    snaps = []

    def beat(H_, hv, dtc, now):
        while todo and t0 + todo[0][0] <= now + 1e-9:
            t_off, nid, to = todo.pop(0)
            BG.move(H_, hv, nid, to, why="script", prio=1, now=t0 + t_off)
        beat2.run(H_, hv, dtc, now)
    with T.Frozen():
        for i in range(int(round(DAY / 120.0))):
            if stub:
                with T.Stub():
                    HS.run(H, hive, 120.0, dt=dt, beat=beat)
            else:
                HS.run(H, hive, 120.0, dt=dt, beat=beat)
            Hc = HS.clone(H)
            BG.flush(Hc, Hc.hives["h1"], Hc.now())
            snaps.append(T.snap(Hc, Hc.hives["h1"], ids))
    return snaps


def windows(A, B, ab):
    out = []
    for lo, hi in ((0, 3), (3, len(A))):
        w = {}
        for h in range(lo, hi):
            for c, k, a, b, s in T.worst(A[h], B[h], rel=0.01, abs_=ab):
                if c not in w or s > w[c][4]:
                    w[c] = ((h + 1) * 120.0 / GH, k, a, b, s)
        top = sorted(w.items(), key=lambda e: -e[1][4])[:3]
        out.append("; ".join("%s %.1f (%s %.4g vs %.4g @%.1fgh)" % (c, v[4], v[1], v[2], v[3], v[0]) for c, v in top))
    return out


T.register()
try:
    H0, hive0, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA)
    script = T.eq_script(H0, hive0)
    for stub in (False, True):
        R = {dt: run(H0, dt, script, ids, stub=stub) for dt in (1.0, 20.0, 120.0)}
        name = "WP-05's stub (every device every beat)" if stub else "the background as built"
        for dt, ab, tag in ((20.0, T.FAR_ABS, "far"), (120.0, T.REMOTE_ABS, "remote")):
            a, b = windows(R[1.0], R[dt], ab)
            print("%s, near vs %s:\n   start (<= 7.2 gh): %s\n   rest  (> 7.2 gh): %s" % (name, tag, a, b))
finally:
    T.forget()
