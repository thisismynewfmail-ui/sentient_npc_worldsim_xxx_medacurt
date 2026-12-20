"""Verifier probe p9: economy._TABS keeps a strong reference to every hive dict whose device table it built (up to
TABS_MAX = 64) - a hive dropped by the game (a world reloaded, a hive gone) stays in memory with all its records.  Build
and settle N large stand-in hives one after the other, drop every reference, and measure what is still allocated
(tracemalloc), with and without clearing _TABS.

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p9_tabs_retain.py <worktree>
"""
import gc
import os
import sys
import tracemalloc

WT = sys.argv[1]
sys.path.insert(0, WT)
sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as TB                       # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402

TB.register()


def one():
    H, hive, ids = TB.large_hive(n=110)
    with TB.Frozen():
        H.s.clock.t += 20.0
        ECO.settle(H, hive, 20.0, H.now())
    return len(hive["devices"])


gc.collect()
tracemalloc.start()
base = tracemalloc.take_snapshot()
for i in range(8):
    one()
gc.collect()
kept = tracemalloc.take_snapshot()
held = sum(s.size_diff for s in kept.compare_to(base, "filename"))
n_tabs = len(getattr(ECO, "_TABS", {}))
getattr(ECO, "_TABS", {}).clear()
gc.collect()
freed = tracemalloc.take_snapshot()
after = sum(s.size_diff for s in freed.compare_to(base, "filename"))
print("8 large stand-in hives built, settled and dropped: %.1f MB still allocated with %d hives in economy._TABS; "
      "%.1f MB once _TABS is cleared" % (held / 1e6, n_tabs, after / 1e6))
TB.forget()
