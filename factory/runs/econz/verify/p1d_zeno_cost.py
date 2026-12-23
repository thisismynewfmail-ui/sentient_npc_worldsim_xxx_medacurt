"""Verifier probe p1d: the cost of the SHED/DIM chatter on B6's 267-device stand-in hive.  The window's generation is
pinned (its _gen) between the decks' need in SHED and in DIM, deck 1's bank just above 0.3, no cells: the cost of one
settle and of one near beat, against the same hive with the generation well above the need (no chatter).

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p1d_zeno_cost.py <worktree>
"""
import os
import sys
import time

WT = sys.argv[1]
sys.path.insert(0, WT)
sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as TB                       # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402
from sentient.hollow import beat2                          # noqa: E402
from sentient.core import errors                           # noqa: E402

CPU = time.thread_time
NOTES = []
_note = errors.note


def note(key, text, *a, **kw):
    NOTES.append(text)
    return _note(key, text, *a, **kw)


errors.note = note
TB.register()
fires = [0]
_fire = ECO._Window._fire


def counted(self, *a, **kw):
    fires[0] += 1
    return _fire(self, *a, **kw)


ECO._Window._fire = counted
if os.environ.get('NOTURNS'):
    ECO._Window._turns = lambda self: None
_gen0 = ECO._Window._gen


def run(G, label, beats=30):
    H, hive, ids = TB.large_hive(n=110)
    x0, z0, x1, z1 = hive["bounds"]
    H.s.player.pos = [(x0 + x1) / 2, hive["y"] - 13.0, (z0 + z1) / 2]
    pw = hive["eco"]["power"]
    pw["bank"] = [0.3002, 0.9, 0.9]
    hive["lumen"] = 0
    pw["lumen_f"] = 0.0
    ECO._Window._gen = (lambda self: (G, 0.0)) if G is not None else _gen0
    fires[0] = 0
    del NOTES[:]
    ms = []
    with TB.Frozen():
        for i in range(beats):
            H.s.clock.t += 1.0
            t0 = CPU()
            beat2.run(H, hive, 1.0, H.now())
            ms.append(1000 * (CPU() - t0))
    ECO._Window._gen = _gen0
    print(label, {"G": G, "events/beat": round(fires[0] / beats, 1), "mean_ms": round(sum(ms) / len(ms), 2),
                  "max_ms": round(max(ms), 2), "notes": len(NOTES), "bank": [round(b, 4) for b in pw["bank"]],
                  "band": list(pw["band"]), "need": [round(x, 3) for x in pw["need"]]})


# the decks' need with deck 1 in DIM and in SHED (deck 1's shed <= 2 kinds idle): from one settle each
def need_at(b1):
    H, hive, ids = TB.large_hive(n=110)
    pw = hive["eco"]["power"]
    pw["bank"] = [b1, 0.9, 0.9]
    with TB.Frozen():
        H.s.clock.t += 1.0
        ECO.settle(H, hive, 1.0, H.now())
    return sum(pw["need"]), pw["band"]


nd, bd = need_at(0.45)
ns, bs = need_at(0.2)
T = 0.92 + 0.06 * 0.6
print("need with deck 1 in DIM %.4f %s, in SHED %.4f %s" % (nd, bd, ns, bs))
run(None, "no pin (the hive's own generation, decks lit):")
run((nd + ns) / 2.0 / T, "generation pinned between the two needs (deck 1 at 0.3002):")
for G in [float(x) for x in os.environ.get("GS", "").split(",") if x]:
    run(G / T, "generation pinned at supply %.3f (deck 1 at 0.3002):" % G)
run(nd * 1.5 / T, "generation pinned well above the need (deck 1 at 0.3002):")
TB.forget()
