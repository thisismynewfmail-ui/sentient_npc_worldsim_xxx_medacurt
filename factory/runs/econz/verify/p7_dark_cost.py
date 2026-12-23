"""Verifier probe p7: the cost of a beat on B6's 267-device stand-in hive while one deck is dark past its grace (its
women kept on the care reserve, no free ward to move them to): the window runs the dark decks' pass at every event
after the grace.  Far (20 s) and remote (120 s) beats, deck 1 dark vs every deck lit; window events per beat and the
number of dark passes.

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p7_dark_cost.py <worktree>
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

CPU = time.thread_time
TB.register()
cnt = {"fire": 0, "dark": 0}
_fire, _dp = ECO._Window._fire, ECO._dark_pass


def fire(self, *a, **kw):
    cnt["fire"] += 1
    return _fire(self, *a, **kw)


def dp(*a, **kw):
    cnt["dark"] += 1
    return _dp(*a, **kw)


ECO._Window._fire = fire
ECO._dark_pass = dp


def go(dt, beats, dark):
    H, hive, ids = TB.large_hive(n=110)
    x0, z0, x1, z1 = hive["bounds"]
    H.s.player.pos = [x1 + (400.0 if dt <= 20 else 3000.0), 61.0, (z0 + z1) / 2.0]
    pw = hive["eco"]["power"]
    hive["lumen"] = 200
    pw["lumen_f"] = 0.0
    if dark:
        t0 = H.now()
        pw["failed"][0] = True
        pw["fail_t"][0] = round(t0 - 30.0, 1)      # (dark 30 s already: its grace out)
        pw["bank"][0] = 0.04
        pw["band"][0] = "failed"
    with TB.Frozen():
        H.s.clock.t += dt
        beat2.run(H, hive, dt, H.now())             # (warm: the first beat lets go and moves what it can)
        cnt["fire"] = cnt["dark"] = 0
        ms = []
        for i in range(beats):
            H.s.clock.t += dt
            t0 = CPU()
            beat2.run(H, hive, dt, H.now())
            ms.append(1000 * (CPU() - t0))
    held1 = sum(1 for d in hive["devices"].values() if ECO.deck_index(d) == 0 for o in d["occ"] if o)
    return {"dt": dt, "deck 1 dark": dark, "events/beat": round(cnt["fire"] / beats, 1),
            "dark passes/beat": round(cnt["dark"] / beats, 1), "mean_ms": round(sum(ms) / len(ms), 2),
            "max_ms": round(max(ms), 2), "held on deck 1": held1, "failed": list(pw["failed"]),
            "cells": round(ECO.lumen_total(hive), 1)}


for dt, beats in ((20.0, 15), (120.0, 6)):
    print(go(dt, beats, False))
    print(go(dt, beats, True))
TB.forget()
