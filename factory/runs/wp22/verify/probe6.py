"""WP-22 verifier probe 6: the A12 worst case decided as the Cantor v2 decides it - specials + allocate on one
_Decision (decide_v2's own order) - not allocate alone.  Run from the worktree root."""
import os
import random
import statistics
import sys
import time

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_cantor2 as T            # noqa: E402
from sentient.hollow import alloc as A     # noqa: E402
from sentient.hollow import cantor as C    # noqa: E402

NOW = T.NOW
for som in (False, True):
    snaps = [T._worst_snap(s, som) for s in range(5)]
    for s in snaps:
        A.allocate(s, NOW, random.Random(0))
    meds_a, meds_s = [], []
    for rnd in range(5):
        ca, cs_ = [], []
        for rep in range(6):
            for s0 in snaps:
                s = dict(s0)
                rng = random.Random(rep)
                c0 = time.process_time()
                D = A._Decision(s, NOW, rng)
                s["appointments"] = C.specials(s, {"heart": {}, "after": {}, "ask": {}, "mv": {}, "view": {}}, NOW,
                                               rng, D=D)
                A.allocate(s, NOW, rng, D=D)
                cs_.append((time.process_time() - c0) * 1000.0)
                c0 = time.process_time()
                A.allocate(dict(s0), NOW, random.Random(rep))
                ca.append((time.process_time() - c0) * 1000.0)
        meds_a.append(statistics.median(ca))
        meds_s.append(statistics.median(cs_))
    print("somnarium=%s: allocate alone %.3f ms; specials + allocate (one _Decision) %.3f ms (round medians %s)"
          % (som, statistics.median(meds_a), statistics.median(meds_s), ["%.2f" % m for m in meds_s]))
