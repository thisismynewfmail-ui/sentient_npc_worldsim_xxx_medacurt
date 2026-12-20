"""Verifier probe p4: the record I/O the ledger's own window does in one beat (ECONOMY 9.3: at most 4 loads and 4 writes a
hive a beat; put_record / release_record from the background go through background.io).  A deck browning out into
RELEASE with many powered holders, and a deck going dark with women to move: record loads and writes per beat at
1 s, 20 s and 120 s beats (counted where they happen: NPCs.load_record, NPCs._write).

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p4_io.py <worktree>
"""
import os
import sys

WT = sys.argv[1]
sys.path.insert(0, WT)
sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as TB                       # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402
from sentient.hollow import beat2                          # noqa: E402

TB.register()


def brownout(dt, secs=240.0):
    H, hive, ids = TB.small_hive(n=30)
    pw = hive["eco"]["power"]
    pw["bank"] = [0.12, 0.12, 0.12]                 # (RELEASE on every deck from the start)
    hive["lumen"] = 0
    pw["lumen_f"] = 0.0
    per = []
    with TB.Meter(H) as mt, TB.Frozen():
        left = secs
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            mt.reset()
            beat2.run(H, hive, step, H.now())
            per.append(mt.reset())
            left -= step
    worst = max(per, key=lambda x: x[0] + x[1])
    tot = (sum(l for l, w in per), sum(w for l, w in per))
    held = sum(1 for d in hive["devices"].values() for o in d["occ"] if o)
    return {"dt": dt, "beats": len(per), "worst beat (loads, writes)": worst, "total": tot,
            "beats over (4, 4)": sum(1 for l, w in per if l > 4 or w > 4), "held at end": held,
            "bands": list(pw["band"])}


for dt in (1.0, 20.0, 120.0):
    print("brown-out:", brownout(dt))
TB.forget()
