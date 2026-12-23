"""WP-22 verifier probe 10: a shift change's roster moves out of the world against the bg budget (5.10: io_moves).
alloc.rosters posts a shift's orders past the budget ('it waits'); cantor._shift carries every one out at once -
out of the world as a pending move.  Run from the worktree root."""
import math
import os
import random
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_cantor2 as T            # noqa: E402
from sentient.hollow import alloc as A     # noqa: E402

NOW, GH = T.NOW, T.GH
woman, dev, snap = T.woman, T.dev, T.snap
n = A.shift_n(NOW)
labour = [dev("gal1", "galley"), dev("gal2", "galley"), dev("som1", "somnarium", free=4), dev("shelf1", "shelfward", free=10)]
grp = [["a1", "a2"], ["b1"], ["c1", "c2", "c3", "c4", "c5"]]
groups = [grp[(i - n) % 3] for i in range(3)]
working, sleeping = groups[n % 3], groups[(n - 1) % 3]
ws = [woman(nid, roster="galley", group="work", st="hold", kind="shelfward", dev="shelf1", world=False, body=None,
            mind=None) for nid in working]
ws += [woman(nid, roster="galley", group="sleep", st="sess", kind="galley", dev="gal1", world=False, body=None,
             mind=None, med={"strain": 0.5}) for nid in sleeping]
print("     working %r sleeping %r" % (working, sleeping))
pool = [woman("p%d" % i, ledger=None, world=False, body=None, mind=None) for i in range(6)]
s = snap(ws + pool, labour, levels={"line": {"sap": 0.2}, "alarm": 0.0}, shift={"n": n, "roster": {"galley": groups}},
         doctrine="labor", movers={"world": 0, "calls": 0, "bg": 1})
ro = A.rosters(s, random.Random(3))
bg = [(m.nid, m.why, m.via) for m in ro["moves"]]
print(("ok   " if len(bg) <= 1 else "BAD  ") + "P18 a shift change out of the world with a bg budget of 1: the rosters post %d "
      "moves %r (cantor._shift carries each out as a pending move, then allocate spends a fresh budget)" % (len(bg), bg))
