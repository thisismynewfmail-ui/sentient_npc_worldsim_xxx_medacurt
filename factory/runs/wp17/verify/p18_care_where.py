"""Probe 18: after the care reserve is spent (12 gh, the suite's dark hive with nothing generating) - where the wards'
women are at 20 s and 120 s steps: held (which kind, which deck and its band), penned, or loose (deck).  Run from the
worktree root."""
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
from sentient.hollow import kindspec as K   # noqa: E402

GH = T.GH
T.register()
try:
    span = ECO.RESERVE_H * GH
    for dt in (20.0, 120.0):
        H2, hv, ids2 = T.small_hive(n=18, kinds=("cradle", "berth", "frame"))
        hv["eco"]["power"]["bank"] = [0.12, 0.12, 0.12]
        hv["lumen"] = int(math.ceil(ECO.care_reserve(hv))) + 1
        hv["eco"]["power"]["lumen_f"] = 0.0
        with T.Frozen():
            HS.run(H2, hv, 2 * span, dt=dt)
        BG.flush(H2, hv, H2.now())
        band = hv["eco"]["power"]["band"]
        out = {}
        for nid in ids2:
            sm = H2.s.npcs.index[nid]
            tk = sm.get("taken") or {}
            did = tk.get("dev")
            if did:
                d = hv["devices"][did]
                key = "held %s deck %d (%s)" % (d["kind"], d.get("deck"), band[K.deck_index(d)])
            elif any(nid in (p.get("occ") or ()) for p in hv["pens"]):
                p = [p for p in hv["pens"] if nid in (p.get("occ") or ())][0]
                key = "penned deck %s (%s)" % (p.get("deck"), band[max(0, int(p.get("deck", 1)) - 1)])
            else:
                key = "%s at y %s" % (tk.get("stage"), round((sm.get("pos") or [0, 0, 0])[1] - hv["y"], 1))
            out[key] = out.get(key, 0) + 1
        print("steps of %4.0f s at %4.1f gh: bands %s heat %s -> %s" % (dt, 2 * span / GH, band,
              [round(x, 2) for x in hv["eco"]["line"]["heat"]], out))
finally:
    T.forget()
