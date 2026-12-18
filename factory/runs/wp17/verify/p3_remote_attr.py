"""Probe 3: the remote gap at 2 game days (lumen cells 5.5 vs 8, a frame's output 4.5 %) - the cursor's stepping
(SUB_MAX / CURSOR_FULL, WP-17's parameters) or the ledger's settle at 120 s (WP-05)?  Runs the EQ hive (no moves) for
2 game days at 1 s (sliced, the reference) and at 120 s with the cursor's steps made finer and finer; and at 120 s with
the ledger settled in 1 s sub-steps (the cursor as built).  Run from the worktree root."""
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
from sentient.hollow import economy as ECO  # noqa: E402

DAY = T.DAY
SECS = float(sys.argv[1]) * DAY if len(sys.argv) > 1 else 2 * DAY


def run(H0, dt, ids, sub=None, full=None, fine_settle=False, every=None):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    saved = (BG.SUB_MAX, BG.CURSOR_FULL, ECO.settle)
    if sub is not None:
        BG.SUB_MAX = sub
    if full is not None:
        BG.CURSOR_FULL = full
    if fine_settle:
        orig = ECO.settle

        def settle(H_, hv, dtc, now):
            t = now - dtc
            out = None
            while t < now - 1e-9:
                s = min(1.0, now - t)
                t += s
                out = orig(H_, hv, s, t)
            return out
        ECO.settle = settle
    try:
        with T.Frozen():
            HS.run(H, hive, SECS, dt=dt)
        BG.flush(H, hive, H.now())
    finally:
        BG.SUB_MAX, BG.CURSOR_FULL, ECO.settle = saved
    return T.snap(H, hive, ids)


def show(tag, X, Y):
    ws = T.worst(X, Y, rel=0.01, abs_={"bank": 1e-9, "line": 1e-9, "med": 1e-9, "lumen": 1e-9})
    print("  %-40s cells %.3f | %s" % (tag, Y["lumen.cells"], "; ".join("%s %.4g vs %.4g" % (k, a, b) for c, k, a, b, s in ws[:4])))


T.register()
try:
    H0, hive0, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA)
    ref = run(H0, 1.0, ids)
    print("reference: 1 s beats, sliced; cells %.3f; %g game days" % (ref["lumen.cells"], SECS / DAY))
    show("120 s as built (3 x 40 s)", ref, run(H0, 120.0, ids))
    show("120 s, 6 steps of 20 s", ref, run(H0, 120.0, ids, sub=6))
    show("120 s, 120 steps of 1 s", ref, run(H0, 120.0, ids, sub=120, full=1.0))
    show("120 s as built, ledger settled each 1 s", ref, run(H0, 120.0, ids, fine_settle=True))
    show("120 s, 1 s steps AND ledger each 1 s", ref, run(H0, 120.0, ids, sub=120, full=1.0, fine_settle=True))
    show("20 s as built", ref, run(H0, 20.0, ids))
finally:
    T.forget()
