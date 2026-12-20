"""WP-22 verifier probe 8: the outgoing heart's session over while the next heart is on her way to her prep seat (a
move standing for her): no handover this decision - does the outgoing heart's own 'done' exit take her out (why 'done',
which _carry_out never marks as a handover)?  Run from the worktree root."""
import os
import random
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_cantor2 as T            # noqa: E402
from sentient.hollow import alloc as A     # noqa: E402
from sentient.hollow import cantor as C    # noqa: E402

NOW, GH = T.NOW, T.GH
hdev, cons, shelf = T.dev("heart1", "inmost", free=0), T.dev("cons1", "consoler"), T.dev("shelf1", "shelfward", free=8)
out = T.woman("ho", st="sess", kind="inmost", dev="heart1", deck=2, end_t=NOW - 5.0, since=NOW - 12 * GH)
nxt = T.woman("hg", appt=True)                     # (her prep-seat order stands)
cs = {"heart": {"heart1": {"next": "hg", "chosen_t": NOW - 50.0, "prepped": NOW - 40.0}}, "after": {}, "ask": {},
      "mv": {}, "view": {}}
s = T.snap([out, nxt], [hdev, cons, shelf])
D = A._Decision(s, NOW, random.Random(1))
s["appointments"] = C.specials(s, cs, NOW, random.Random(1), D=D)
mv = A.allocate(s, NOW, random.Random(1), D=D)
got = [(m.nid, m.dest, m.why, m.prio) for m in mv if m.nid in ("ho", "hg")]
print(("ok   " if not any(m[0] == "ho" and m[2] != "handover" for m in got) else "BAD  ")
      + "P15 the heart's session over, the next heart on her way to her prep seat: appointments %r -> moves %r"
      % (s["appointments"], got))
