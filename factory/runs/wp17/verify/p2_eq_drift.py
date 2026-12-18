"""Probe 2: is EQ's near-vs-remote gap an end-of-run lag or a drift that grows with time?  And whose is it - the
background's cursor or the ledger's settle (WP-05)?  Runs the EQ hive (no moves, then with the five scripted moves)
over 1 and 2 game days at 1 s (sliced), 20 s and 120 s; the same with WP-05's stub cursor (every device every beat).
Prints the worst disagreements per category.  Run from the worktree root."""
import os
import sys
import time

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
import hollowstand as HS                    # noqa: E402
from sentient.hollow import background as BG  # noqa: E402
from sentient.hollow import beat2           # noqa: E402

DAY = T.DAY


def run(H0, dt, secs, ids, stub=False, script=None):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    t0 = H.now()
    todo = sorted(script or ())

    def beat(H_, hv, dtc, now):
        while todo and t0 + todo[0][0] <= now + 1e-9:
            t_off, nid, to = todo.pop(0)
            BG.move(H_, hv, nid, to, why="script", prio=1, now=t0 + t_off)
        beat2.run(H_, hv, dtc, now)
    with T.Frozen():
        if stub:
            with T.Stub():
                HS.run(H, hive, secs, dt=dt, beat=beat)
        else:
            HS.run(H, hive, secs, dt=dt, beat=beat)
    BG.flush(H, hive, H.now())
    return T.snap(H, hive, ids), hive


def show(tag, X, Y, rel=0.01):
    ws = T.worst(X, Y, rel=rel, abs_={"bank": 1e-9, "line": 1e-9, "med": 1e-9, "lumen": 1e-9})
    print("  %-34s %s" % (tag, "; ".join("%s %.4g vs %.4g (d %.3g)" % (k, a, b, abs(a - b)) for c, k, a, b, s in ws[:6])))


T.register()
try:
    H0, hive0, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA)
    script = T.eq_script(H0, hive0)
    for secs in (DAY, 2 * DAY):
        print("== %g game days, no moves" % (secs / DAY))
        t = time.time()
        R = {dt: run(H0, dt, secs, ids)[0] for dt in (1.0, 20.0, 120.0)}
        S = {dt: run(H0, dt, secs, ids, stub=True)[0] for dt in (1.0, 120.0)}
        show("bg 1 vs bg 20", R[1.0], R[20.0])
        show("bg 1 vs bg 120", R[1.0], R[120.0])
        show("stub 1 vs stub 120", S[1.0], S[120.0])
        show("bg 120 vs stub 120", R[120.0], S[120.0])
        show("bg 1 vs stub 1", R[1.0], S[1.0])
        print("  lumen.cells: bg1 %.3f bg20 %.3f bg120 %.3f stub1 %.3f stub120 %.3f (%.1f s)"
              % (R[1.0]["lumen.cells"], R[20.0]["lumen.cells"], R[120.0]["lumen.cells"], S[1.0]["lumen.cells"],
                 S[120.0]["lumen.cells"], time.time() - t))
    print("== 1 game day, the five moves")
    R = {dt: run(H0, dt, DAY, ids, script=script)[0] for dt in (1.0, 120.0)}
    show("bg 1 vs bg 120 (moves)", R[1.0], R[120.0])
finally:
    T.forget()
