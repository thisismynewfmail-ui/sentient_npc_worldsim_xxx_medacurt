"""Probe 6: EQ sampled ALONG the game day, not only at its end - the EQ hive with the five scripted moves at 1 s
(sliced), 20 s and 120 s; the full snapshot (stocks, lines, banks, cells, outputs, sessions, bodies; every device
flushed to the sample time on a copy) every 120 clock s (2.4 gh: a whole number of beats at each tier); the worst score per category and the hour it happened, with
the suite's own tolerances (FAR_ABS / REMOTE_ABS, 1 %).  Run from the worktree root."""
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
DAYS = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0


def run(H0, dt, script, ids):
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
        for i in range(int(round(DAYS * DAY / 120.0))):
            HS.run(H, hive, 120.0, dt=dt, beat=beat)      # (120 s: a whole number of beats at every tier)
            Hc = HS.clone(H)
            BG.flush(Hc, Hc.hives["h1"], Hc.now())
            snaps.append(T.snap(Hc, Hc.hives["h1"], ids))
    return snaps


T.register()
try:
    H0, hive0, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA)
    script = T.eq_script(H0, hive0)
    R = {dt: run(H0, dt, script, ids) for dt in (1.0, 20.0, 120.0)}
    for dt, ab, tag in ((20.0, T.FAR_ABS, "far"), (120.0, T.REMOTE_ABS, "remote")):
        worst = {}
        for h in range(len(R[1.0])):
            for c, k, a, b, s in T.worst(R[1.0][h], R[dt][h], rel=0.01, abs_=ab):
                if c not in worst or s > worst[c][4]:
                    worst[c] = (h + 1, k, a, b, s)
        print("== near vs %s, sampled every 120 clock s over %g day(s), the suite's tolerances (score <= 1 passes):"
              % (tag, DAYS))
        for c, (h, k, a, b, s) in sorted(worst.items(), key=lambda e: -e[1][4]):
            print("   %-6s worst score %6.2f at %5.1f gh: %s %.4g vs %.4g" % (c, s, h * 120.0 / GH, k, a, b))
        end = T.worst(R[1.0][-1], R[dt][-1], rel=0.01, abs_=ab)
        print("   at the end only: worst score %.2f (%s)" % (end[0][4], end[0][1]))
finally:
    T.forget()
