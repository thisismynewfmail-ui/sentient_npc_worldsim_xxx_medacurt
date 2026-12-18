"""Probe 9: D6's hive over 3 game days - for each deck, its band and the women held on it while it is FAILED, every
2.4 gh, at 20 s and 120 s steps (and the one-day steps' end).  D3: a dark deck's women are moved to the other decks'
wards within 1 gh; does that hold at every cadence?  Run from the worktree root."""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
import hollowstand as HS                    # noqa: E402
from sentient.hollow import background as BG  # noqa: E402
from sentient.hollow import kindspec as K   # noqa: E402

DAY, GH = T.DAY, T.GH


def trace(H0, dt, days=3):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    rows = []
    dark_since = [None, None, None]
    worst = [0.0, 0.0, 0.0]
    with T.Frozen():
        for i in range(int(round(days * DAY / 120.0))):
            HS.run(H, hive, 120.0, dt=dt)
            now = H.now()
            pw = hive["eco"]["power"]
            on = [[], [], []]
            for d in hive["devices"].values():
                for o in d.get("occ") or ():
                    if o:
                        on[K.deck_index(d)].append(d["kind"])
            for di in range(3):
                if pw["failed"][di] and on[di]:
                    if dark_since[di] is None:
                        dark_since[di] = now
                    worst[di] = max(worst[di], now - dark_since[di])
                else:
                    dark_since[di] = None
            rows.append((now, list(pw["band"]), [len(x) for x in on],
                         [sorted(set(x)) if pw["failed"][di] else None for di, x in enumerate(on)],
                         [round(v, 2) for v in hive["eco"]["line"]["heat"]]))
    return rows, worst


T.register()
try:
    kinds = ("frame", "loom", "cocoon", "organ", "memory", "echo", "dynamo", "cradle", "berth", "bx_press")
    H0, hive0, ids = T.small_hive(n=30, kinds=kinds)
    for dt in (20.0, 120.0):
        rows, worst = trace(H0, dt)
        print("== steps of %g s: the longest time women stayed held on a FAILED deck, per deck: %s gh"
              % (dt, [round(w / GH, 1) for w in worst]))
        last = None
        for now, band, n, dark_kinds, heat in rows:
            key = (tuple(band), tuple(n))
            if key != last:
                print("   %5.1f gh  bands %-28s held per deck %-12s on a failed deck: %s  heat %s"
                      % ((now - rows[0][0] + 120.0) / GH, band, n, dark_kinds, heat))
                last = key
finally:
    T.forget()
