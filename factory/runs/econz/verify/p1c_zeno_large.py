"""Verifier probe p1c: the band chatter of p1 on B6's 267-device stand-in hive - every deck's bank at the SHED/DIM
boundary with the generation between the decks' need in SHED and in DIM.  The cost of a near / far / remote beat.

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p1c_zeno_large.py <worktree>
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
from sentient.hollow import kindspec as KS                 # noqa: E402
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


def needs_at(bank):
    H, hive, ids = TB.large_hive(n=110)
    pw = hive["eco"]["power"]
    pw["bank"] = [bank] * 3
    with TB.Frozen():
        H.s.clock.t += 1.0
        ECO.settle(H, hive, 1.0, H.now())
    return list(pw["need"]), pw["gen"], pw.get("supply"), list(pw["band"])


n_dim, g0, s0, b_dim = needs_at(0.45)
n_shed, _, _, b_shed = needs_at(0.2)
T = s0 / g0 if g0 else 0.956
print("need DIM", [round(x, 4) for x in n_dim], b_dim, "need SHED", [round(x, 4) for x in n_shed], b_shed,
      "gen", g0, "T", round(T, 4))
target = (sum(n_dim) + sum(n_shed)) / 2.0
row = KS.SPECS["bx_gen"]
base_p = row["makes"]["power"]
# the dynamo walkers' generation: gen less the 6 stand-in generators' at base_p
g_dyn = g0 - 6 * base_p
p = max(0.0, (target / T - g_dyn) / 6.0)
row["makes"]["power"] = p
ECO._ROWS.clear()
print("bx_gen power %.4f -> %.4f (supply target %.4f)" % (base_p, p, target))


def go(dt, beats, player_off):
    H, hive, ids = TB.large_hive(n=110)
    x0, z0, x1, z1 = hive["bounds"]
    H.s.player.pos = [x1 + player_off, 61.0, (z0 + z1) / 2.0] if player_off else [(x0 + x1) / 2, hive["y"] - 13.0,
                                                                                   (z0 + z1) / 2]
    pw = hive["eco"]["power"]
    pw["bank"] = [float(os.environ.get("B0", "0.3001"))] * 3
    hive["lumen"] = 0
    pw["lumen_f"] = 0.0
    fires[0] = 0
    del NOTES[:]
    ms = []
    with TB.Frozen():
        for i in range(beats):
            H.s.clock.t += dt
            t0 = CPU()
            beat2.run(H, hive, dt, H.now())
            ms.append(1000 * (CPU() - t0))
    return {"dt": dt, "beats": beats, "events/beat": round(fires[0] / beats, 1), "mean_ms": round(sum(ms) / len(ms), 2),
            "max_ms": round(max(ms), 2), "notes": len(NOTES), "bank": [round(b, 4) for b in pw["bank"]],
            "band": list(pw["band"]), "gen": pw["gen"], "need": [round(x, 3) for x in pw["need"]], "dis": pw.get("dis"), "cells": round(ECO.lumen_total(hive), 2)}



best = float(os.environ.get("P", "0.169"))
row["makes"]["power"] = best
ECO._ROWS.clear()
print("fixed p=%.3f" % best)
print(go(1.0, 60, 0))
print(go(20.0, 10, 400.0))
print(go(120.0, 4, 3000.0))
TB.forget()
