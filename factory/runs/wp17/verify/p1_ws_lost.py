"""Probe 1: an occupant's own clock that stands past a landing's ETA (left_world at t_lw, the device last worked before
the ETA) - does work_one(dev, eta) drop it, so the next turn works her again over [eta, t_lw] (time the world ticked
her)?  Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this>."""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
from sentient.hollow import background as BG  # noqa: E402

T.register()
try:
    H, hive, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA + (("bx_press", 2),))
    devs = hive["devices"]
    spare_px = sorted(d for d in devs if ":bx_press:8" in d)
    presses = sorted(H.devices.devices_of(hive, "bx_press"), key=lambda d: d["id"])
    # X: a press with one woman (A) and a free slot
    X = None
    for d in presses:
        if d["occ"][0] and not d["occ"][1]:
            X = d
            break
    if X is None:
        X = presses[0]
        X["occ"][1] = None
    A = X["occ"][0]
    # B: another press's woman, moved INTO X's free slot
    B = [d["occ"][0] for d in presses if d is not X and d["occ"][0]][0]
    t0 = H.now()
    for d in devs.values():
        d["wt"] = t0
    m = BG.move(H, hive, B, X["id"], why="p1", prio=1, now=t0 - 1000.0 + 5.0)   # ETA long due
    eta = m["eta"]
    print("move B -> X: eta", eta - t0, "(relative to t0)")
    # make B's ETA t0 + 5 exactly (her legs are irrelevant here)
    m["eta"] = t0 + 5.0
    # A was in the world from before t0 until t_lw = t0 + 10 (the world ticked her), then left it
    t_lw = t0 + 10.0
    BG.left_world(H, A, t_lw)
    print("A's own clock after left_world:", X.get("ws"))
    T.Bx.LOG.clear()
    # the landing beat at t0 + 12 (only the landing: call _land directly through cursor with a tiny dtc so the slice
    # does not reach X first)
    now = t0 + 12.0
    H.s.clock.t = now
    BG._budget(hive, now)
    BG._land(H, hive, now)
    print("after the landing: X.wt", X["wt"] - t0, "X.ws", X.get("ws"))
    # now flush X to now: whatever A gets here is her bg over [her clock, now]
    BG.work_one(H, hive, X, now)
    spans = [s for s in T.Bx.LOG.get(A, ())]
    print("A's spans (relative):", [(round(a - t0, 2), round(b - t0, 2), d) for a, b, d in spans])
    total = sum(b - a for a, b, d in spans)
    print("A worked out of the world for %.2f s; she was out of it only from t_lw: %.2f s" % (total, now - t_lw))
    print("RESULT:", "DOUBLE-COUNTED %.2f s" % (total - (now - t_lw)) if total > (now - t_lw) + 1e-6 else "exact")
finally:
    T.forget()
