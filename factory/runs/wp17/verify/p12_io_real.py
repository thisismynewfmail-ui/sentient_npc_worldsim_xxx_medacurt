"""Probe 12: the I/O cap (9.3: at most 4 record loads and 4 writes a hive a beat from the background) as the stand-in
hive really does it - the large stand-in hive (and the small one) far away for a game day of 20 s beats, the v1
Cantor on (its orders adopted as moves) and off; the record loads and writes counted where they happen (NPCs.
load_record, _write), per beat, and who made them (the background's own landings and queue vs the rest of the
beat).  Run from the worktree root."""
import os
import sys
import traceback

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
import hollowstand as HS                    # noqa: E402
from sentient.hollow import background as BG  # noqa: E402
from sentient.hollow import beat2           # noqa: E402

DAY = T.DAY


def measure(H, hive, frozen, beats=int(DAY / 20.0)):
    mgr = H.s.npcs
    lf, wf = mgr.load_record, mgr._write
    who = {"bg": [0, 0], "other": [0, 0]}
    inside = [0]
    per = []
    cur = [0, 0]

    def load(nid):
        cur[0] += 1
        who["bg" if inside[0] else "other"][0] += 1
        return lf(nid)

    def write(d):
        cur[1] += 1
        who["bg" if inside[0] else "other"][1] += 1
        return wf(d)
    mgr.load_record, mgr._write = load, write
    sv_land, sv_step = BG._land, BG.io_step

    def land(*a, **k):
        inside[0] += 1
        try:
            return sv_land(*a, **k)
        finally:
            inside[0] -= 1

    def step(*a, **k):
        inside[0] += 1
        try:
            return sv_step(*a, **k)
        finally:
            inside[0] -= 1
    BG._land, BG.io_step = land, step
    H.s.player.pos = [hive["x"] + 400.0, 61.0, hive["z"]]
    try:
        ctx = T.Frozen() if frozen else None
        if ctx:
            ctx.__enter__()
        try:
            for i in range(beats):
                cur[0] = cur[1] = 0
                H.s.clock.t += 20.0
                beat2.run(H, hive, 20.0, H.now())
                per.append(tuple(cur))
        finally:
            if ctx:
                ctx.__exit__(None, None, None)
    finally:
        del mgr.load_record
        del mgr._write
        BG._land, BG.io_step = sv_land, sv_step
    over = [p for p in per if p[0] > BG.IO_LOADS or p[1] > BG.IO_WRITES]
    return max(p[0] for p in per), max(p[1] for p in per), len(over), len(per), who


T.register()
try:
    for name, mk in (("small (30 women)", lambda: T.small_hive(n=30, kinds=T.EQ_KINDS + ("maw",))),
                     ("large stand-in (110 women)", lambda: T.large_hive(n=110))):
        for frozen in (True, False):
            try:
                H, hive, ids = mk()
                ml, mw, n_over, n, who = measure(H, hive, frozen)
                print("%-28s Cantor %-4s: max %d loads / %d writes in a beat; %d of %d beats over (4, 4); the "
                      "background's own (landings, queue) %s, the rest of the beat %s"
                      % (name, "off" if frozen else "on", ml, mw, n_over, n, who["bg"], who["other"]))
            except Exception:
                traceback.print_exc()
finally:
    T.forget()
