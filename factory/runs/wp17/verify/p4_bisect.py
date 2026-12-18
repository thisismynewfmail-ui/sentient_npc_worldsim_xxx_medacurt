"""Probe 4: which step of the v2 beat makes the 120 s run differ from the 1 s run (lumen cells, the frames' gems) over
2 game days when the cursor and the settle are both sub-stepped at 1 s?  Each other step of beat2 sub-stepped in turn.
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
from sentient.hollow import beat2           # noqa: E402
from sentient.hollow import economy as ECO  # noqa: E402
from sentient.hollow import cantor as CANTOR  # noqa: E402
from sentient.hollow import alien_mind as AM  # noqa: E402

DAY = T.DAY
SECS = float(sys.argv[1]) * DAY if len(sys.argv) > 1 else 2 * DAY


def sub_dtc(fn, pos_dtc, pos_now):
    """fn(..., dtc at pos_dtc, now at pos_now, ...) run in 1 s steps."""
    def run(*a):
        a = list(a)
        dtc, now = float(a[pos_dtc]), float(a[pos_now])
        t = now - dtc
        out = None
        while t < now - 1e-9:
            s = min(1.0, now - t)
            t += s
            a[pos_dtc], a[pos_now] = s, t
            out = fn(*a)
        return out
    return run


def run(H0, dt, ids, subs=()):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    saved = {}
    targets = {"settle": (ECO, "settle", 2, 3), "advance": (CANTOR, "advance", 2, 3), "bg_hive": (AM, "bg_hive", 2, 3),
               "drift": (beat2, "drift_and_escapes", 2, 3)}
    for name in subs:
        if name == "cursor":
            continue
        mod, attr, pd, pn = targets[name]
        saved[name] = getattr(mod, attr)
        setattr(mod, attr, sub_dtc(saved[name], pd, pn))
    sb = (BG.SUB_MAX, BG.CURSOR_FULL)
    if "cursor" in subs:
        BG.SUB_MAX, BG.CURSOR_FULL = 120, 1.0
    try:
        with T.Frozen():
            HS.run(H, hive, SECS, dt=dt)
        BG.flush(H, hive, H.now())
    finally:
        for name, f in saved.items():
            mod, attr, pd, pn = targets[name]
            setattr(mod, attr, f)
        BG.SUB_MAX, BG.CURSOR_FULL = sb
    S = T.snap(H, hive, ids)
    gems = sum(v for k, v in S.items() if k.startswith("out.") and ":frame:" in k)
    return S, gems, dict(hive.get("stats") or {})


T.register()
try:
    H0, hive0, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA)
    ref, g, st = run(H0, 1.0, ids)
    print("1 s: cells %.3f frames' out %.3f stats %s" % (ref["lumen.cells"], g, st))
    for subs in ((), ("cursor", "settle"), ("cursor", "settle", "advance"), ("cursor", "settle", "bg_hive"),
                 ("cursor", "settle", "drift"), ("cursor", "settle", "advance", "bg_hive", "drift")):
        S, g, st = run(H0, 120.0, ids, subs)
        ws = T.worst(ref, S, rel=0.01, abs_={"bank": 1e-9, "line": 1e-9, "med": 1e-9, "lumen": 1e-9})
        print("120 s sub-stepped %-45s cells %.3f frames' out %.3f stats %s | %s"
              % ("+".join(subs) or "(none)", S["lumen.cells"], g, st,
                 "; ".join("%s %.4g vs %.4g" % (k, a, b) for c, k, a, b, s in ws[:3])))
finally:
    T.forget()
