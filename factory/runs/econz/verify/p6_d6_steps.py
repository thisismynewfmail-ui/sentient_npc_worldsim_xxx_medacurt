"""Verifier probe p6: D6's 3-day hive (test_hollow_background.py sec_d6's first part: one-day steps at the remote tier)
run at 20 s, 120 s and one-day steps alike - the same women in the same places, the same decks dark, the same cells?
(The suite runs it in one-day steps only, and relaxed its held count from >= 14 to >= 5 at this package.)

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p6_d6_steps.py <worktree> [days]
"""
import os
import sys

WT = sys.argv[1]
DAYS = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
sys.path.insert(0, WT)
sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as TB                       # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402
from sentient.hollow import beat2                          # noqa: E402

TB.register()
EVENTS = []
_fail, _unfail, _rel = ECO._Window.fail, ECO._Window.unfail, ECO._Window.release_one


def fail(self, d):
    EVENTS.append(("dark", d + 1, round(self.t, 1)))
    return _fail(self, d)


def unfail(self, d, why):
    EVENTS.append(("lit", d + 1, round(self.t, 1)))
    return _unfail(self, d, why)


def rel(self, d):
    got = _rel(self, d)
    if got is not None:
        EVENTS.append(("release", d + 1, round(self.t, 1)))
    return got


ECO._Window.fail, ECO._Window.unfail, ECO._Window.release_one = fail, unfail, rel
DAY = ECO.GAME_DAY
GH = ECO.GAME_HOUR


def run(dt):
    kinds = ("frame", "loom", "cocoon", "organ", "memory", "echo", "dynamo", "cradle", "berth", "bx_press")
    H, hive, ids = TB.small_hive(n=30, kinds=kinds)
    t = H.now()
    t0 = t
    del EVENTS[:]
    fail_seen = {}
    with TB.Frozen():
        left = DAYS * DAY
        while left > 1e-9:
            step = min(dt, left)
            t += step
            H.s.clock.t = t
            beat2.run(H, hive, step, t)
            pw = hive["eco"]["power"]
            for d in range(3):
                if pw["failed"][d] and d not in fail_seen:
                    fail_seen[d] = round((t - t0) / GH, 2)
            left -= step
    pw = hive["eco"]["power"]
    stage = {}
    for nid in ids:
        st = (H.s.npcs.index[nid].get("taken") or {}).get("stage")
        stage[st] = stage.get(st, 0) + 1
    places = {nid: TB.where(H, nid) for nid in ids}
    return {"dt": dt, "stages": stage, "bands": list(pw["band"]), "banks": [round(b, 3) for b in pw["bank"]],
            "cells": round(ECO.lumen_total(hive), 2), "first dark (gh)": fail_seen,
            "alive": all(H.s.npcs.index[n].get("alive") for n in ids), "events": [(k, d, round((tt - t0) / GH, 2)) for k, d, tt in EVENTS if k != "release"], "releases": len([e for e in EVENTS if e[0] == "release"])}, places


res = {}
for dt in (20.0, 120.0, DAY):
    r, places = run(dt)
    res[dt] = places
    print(r)
same = {dt: sum(1 for n in res[20.0] if res[dt][n] == res[20.0][n]) for dt in res}
print("women in the same place as at 20 s steps (of %d):" % len(res[20.0]), same)
TB.forget()
