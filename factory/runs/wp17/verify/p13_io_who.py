"""Probe 13: who makes the record loads/writes of a far beat past the cap (the stack's first frames outside the NPC
manager), the large stand-in hive with the Cantor off and the small one with it on.  Run from the worktree root."""
import os
import sys
import traceback
from collections import Counter

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
from sentient.hollow import beat2           # noqa: E402

DAY = T.DAY


def who_calls():
    st = traceback.extract_stack()[:-2]
    names = [f"{os.path.basename(f.filename)}:{f.name}" for f in st if "sentient/hollow" in f.filename]
    return " < ".join(reversed(names[-3:])) if names else "?"


T.register()
try:
    for name, mk, frozen in (("large, Cantor off", lambda: T.large_hive(n=110), True),
                             ("small, Cantor on", lambda: T.small_hive(n=30, kinds=T.EQ_KINDS), False)):
        H, hive, ids = mk()
        mgr = H.s.npcs
        lf, wf = mgr.load_record, mgr._write
        c = Counter()

        def load(nid):
            c["load " + who_calls()] += 1
            return lf(nid)

        def write(d):
            c["write " + who_calls()] += 1
            return wf(d)
        mgr.load_record, mgr._write = load, write
        H.s.player.pos = [hive["x"] + 400.0, 61.0, hive["z"]]
        ctx = T.Frozen() if frozen else None
        if ctx:
            ctx.__enter__()
        for i in range(int(DAY / 20.0)):
            H.s.clock.t += 20.0
            beat2.run(H, hive, 20.0, H.now())
        if ctx:
            ctx.__exit__(None, None, None)
        print("==", name)
        for k, v in c.most_common(12):
            print("   %4d  %s" % (v, k))
finally:
    T.forget()
